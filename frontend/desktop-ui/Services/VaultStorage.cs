using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.AccessControl;
using System.Security.Cryptography;
using System.Security.Principal;
using System.Text;
using System.Text.Json;
using Microsoft.Win32;
using NovaSignalDesktop.Models;

namespace NovaSignalDesktop.Services;

public class VaultStorage
{
    private readonly string _vaultDir;
    private readonly string _vaultFile;

    // Optional master password (not stored). If set, used as additional entropy.
    private byte[]? _masterEntropy;

    // Static app salt to combine with master password entropy
    private static readonly byte[] AppSalt = Encoding.UTF8.GetBytes("NovaVault-v1::NovaSignalDesktop");

    public VaultStorage()
    {
        var appData = Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData);
        _vaultDir = Path.Combine(appData, "NovaSignal", "NovaVault");
        _vaultFile = Path.Combine(_vaultDir, "vault.json");
    }

    public void SetMasterPassword(string? password)
    {
        if (string.IsNullOrEmpty(password))
        {
            _masterEntropy = null;
            return;
        }
        // Derive 32 bytes using PBKDF2
        using var derive = new Rfc2898DeriveBytes(password, AppSalt, 100_000, HashAlgorithmName.SHA256);
        _masterEntropy = derive.GetBytes(32);
    }

    public void SetMasterEntropy(byte[] entropy)
    {
        _masterEntropy = entropy;
    }

    private byte[] GetEntropy()
    {
        if (_masterEntropy == null) return AppSalt;
        // Combine salt + master entropy
        var combined = new byte[AppSalt.Length + _masterEntropy.Length];
        Buffer.BlockCopy(AppSalt, 0, combined, 0, AppSalt.Length);
        Buffer.BlockCopy(_masterEntropy, 0, combined, AppSalt.Length, _masterEntropy.Length);
        return combined;
    }

    public VaultFileModel Load()
    {
        try
        {
            if (!File.Exists(_vaultFile)) return new VaultFileModel();
            string json = File.ReadAllText(_vaultFile, Encoding.UTF8);
            var model = JsonSerializer.Deserialize<VaultFileModel>(json) ?? new VaultFileModel();

            // Backward compatibility: ensure profiles exist
            if (string.IsNullOrWhiteSpace(model.CurrentProfile)) model.CurrentProfile = "default";
            if (model.Profiles == null || model.Profiles.Count == 0)
                model.Profiles = new List<string> { "default" };
            if (!model.Profiles.Contains(model.CurrentProfile))
                model.Profiles.Add(model.CurrentProfile);

            return model;
        }
        catch
        {
            // If anything goes wrong reading/deserializing, return empty vault (do not throw to avoid leaking info)
            return new VaultFileModel();
        }
    }

    public void Save(VaultFileModel model)
    {
        Exception? writeEx = null;
        try
        {
            Directory.CreateDirectory(_vaultDir);
            var json = JsonSerializer.Serialize(model, new JsonSerializerOptions { WriteIndented = true });
            var tmp = _vaultFile + ".tmp";
            File.WriteAllText(tmp, json, Encoding.UTF8);
            // Replace atomically where possible
            if (File.Exists(_vaultFile))
            {
                File.Copy(tmp, _vaultFile, overwrite: true);
                File.Delete(tmp);
            }
            else
            {
                File.Move(tmp, _vaultFile);
            }
        }
        catch (Exception ex)
        {
            writeEx = ex;
        }

        try
        {
            // Restrict file permissions to current user only (Windows)
            var fileInfo = new FileInfo(_vaultFile);
            var fs = new FileSecurity();
            var user = WindowsIdentity.GetCurrent().User;
            if (user != null)
            {
                fs.SetOwner(user);
                fs.SetAccessRuleProtection(isProtected: true, preserveInheritance: false);
                fs.AddAccessRule(new FileSystemAccessRule(user, FileSystemRights.FullControl, AccessControlType.Allow));
                fileInfo.SetAccessControl(fs);
            }
            File.SetAttributes(_vaultFile, FileAttributes.Hidden);
        }
        catch
        {
            // Best-effort; ignore if ACL/attribute setting fails
        }

        if (writeEx != null)
        {
            // Log error for diagnostics
            try
            {
                var logDir = Path.Combine(_vaultDir, "logs");
                Directory.CreateDirectory(logDir);
                var logPath = Path.Combine(logDir, "vault.log");
                File.AppendAllText(logPath, DateTime.UtcNow.ToString("o") + " Save error: " + writeEx.Message + Environment.NewLine);
            }
            catch { }
            // Re-throw so UI can inform the user
            throw new IOException("Failed to save NovaVault file: " + writeEx.Message, writeEx);
        }
    }

    public string Encrypt(string plaintext)
    {
        var bytes = Encoding.UTF8.GetBytes(plaintext);
        var entropy = GetEntropy();
        var cipher = ProtectedData.Protect(bytes, entropy, DataProtectionScope.CurrentUser);
        return Convert.ToBase64String(cipher);
    }

    public string Decrypt(string base64Cipher)
    {
        var cipher = Convert.FromBase64String(base64Cipher);
        var entropy = GetEntropy();
        var plain = ProtectedData.Unprotect(cipher, entropy, DataProtectionScope.CurrentUser);
        return Encoding.UTF8.GetString(plain);
    }

    public void Upsert(string providerId, string keyName, string value, string? profile = null)
    {
        var model = Load();
        var prof = string.IsNullOrWhiteSpace(profile) ? model.CurrentProfile : profile!;
        var existing = model.Entries.FirstOrDefault(e => e.ProviderId == providerId && e.KeyName == keyName && (e.Profile == prof || string.IsNullOrEmpty(e.Profile)));
        var cipher = Encrypt(value);
        if (existing == null)
        {
            model.Entries.Add(new VaultEntry
            {
                ProviderId = providerId,
                KeyName = keyName,
                Profile = prof,
                Cipher = cipher,
                UpdatedUtc = DateTime.UtcNow
            });
        }
        else
        {
            existing.Cipher = cipher;
            existing.Profile = prof;
            existing.UpdatedUtc = DateTime.UtcNow;
        }
        Save(model);
    }

    public bool TryGet(string providerId, string keyName, out string? value, string? profile = null)
    {
        try
        {
            var model = Load();
            var prof = string.IsNullOrWhiteSpace(profile) ? model.CurrentProfile : profile!;
            var existing = model.Entries
                .Where(e => e.ProviderId == providerId && e.KeyName == keyName)
                .OrderByDescending(e => e.Profile == prof) // prefer exact profile match
                .FirstOrDefault();
            if (existing == null)
            {
                value = null;
                return false;
            }
            value = Decrypt(existing.Cipher);
            return true;
        }
        catch
        {
            value = null;
            return false;
        }
    }

    public DateTime? GetLastUpdated(string providerId, string keyName, string? profile = null)
    {
        var model = Load();
        var prof = string.IsNullOrWhiteSpace(profile) ? model.CurrentProfile : profile!;
        return model.Entries
            .Where(e => e.ProviderId == providerId && e.KeyName == keyName)
            .OrderByDescending(e => e.Profile == prof)
            .FirstOrDefault()?.UpdatedUtc;
    }

    public void SetCurrentProfile(string profile)
    {
        var model = Load();
        if (!model.Profiles.Contains(profile))
            model.Profiles.Add(profile);
        model.CurrentProfile = profile;
        Save(model);
    }

    public List<string> GetProfiles()
    {
        var model = Load();
        if (model.Profiles == null || model.Profiles.Count == 0)
        {
            model.Profiles = new List<string> { "default" };
            Save(model);
        }
        return model.Profiles;
    }

    // Export/import encrypted vault (portable)
    public void ExportEncrypted(string filePath, string passphrase)
    {
        var model = Load();
        var plain = JsonSerializer.SerializeToUtf8Bytes(model);

        // derive key
        using var rng = RandomNumberGenerator.Create();
        byte[] salt = new byte[16]; rng.GetBytes(salt);
        using var kdf = new Rfc2898DeriveBytes(passphrase, salt, 150_000, HashAlgorithmName.SHA256);
        byte[] key = kdf.GetBytes(32);

        // encrypt
        byte[] nonce = new byte[12]; rng.GetBytes(nonce);
        byte[] cipher = new byte[plain.Length];
        byte[] tag = new byte[16];
using (var aes = new AesGcm(key, 16))
        {
            aes.Encrypt(nonce, plain, cipher, tag);
        }

        using var fs = new FileStream(filePath, FileMode.Create, FileAccess.Write);
        using var bw = new BinaryWriter(fs);
        bw.Write(Encoding.ASCII.GetBytes("NVLT1"));
        bw.Write(salt.Length); bw.Write(salt);
        bw.Write(nonce.Length); bw.Write(nonce);
        bw.Write(tag.Length); bw.Write(tag);
        bw.Write(cipher.Length); bw.Write(cipher);
    }

    public bool ImportEncrypted(string filePath, string passphrase)
    {
        try
        {
            using var fs = new FileStream(filePath, FileMode.Open, FileAccess.Read);
            using var br = new BinaryReader(fs);
            var magic = br.ReadBytes(5);
            if (Encoding.ASCII.GetString(magic) != "NVLT1") return false;
            int saltLen = br.ReadInt32(); var salt = br.ReadBytes(saltLen);
            int nonceLen = br.ReadInt32(); var nonce = br.ReadBytes(nonceLen);
            int tagLen = br.ReadInt32(); var tag = br.ReadBytes(tagLen);
            int cipherLen = br.ReadInt32(); var cipher = br.ReadBytes(cipherLen);

            using var kdf = new Rfc2898DeriveBytes(passphrase, salt, 150_000, HashAlgorithmName.SHA256);
            byte[] key = kdf.GetBytes(32);

            byte[] plain = new byte[cipher.Length];
using (var aes = new AesGcm(key, 16))
            {
                aes.Decrypt(nonce, cipher, tag, plain);
            }
            var model = JsonSerializer.Deserialize<VaultFileModel>(plain);
            if (model == null) return false;
            Save(model);
            return true;
        }
        catch
        {
            return false;
        }
    }
}
