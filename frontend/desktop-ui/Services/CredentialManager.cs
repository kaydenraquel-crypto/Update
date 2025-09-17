using System;
using System.Runtime.InteropServices;
using System.Text;

namespace NovaSignalDesktop.Services;

// Minimal wrapper for Windows Credential Manager (Generic credentials)
public static class CredentialManager
{
    private const int CRED_TYPE_GENERIC = 1;

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    private struct CREDENTIAL
    {
        public int Flags;
        public int Type;
        public string TargetName;
        public string Comment;
        public System.Runtime.InteropServices.ComTypes.FILETIME LastWritten;
        public int CredentialBlobSize;
        public IntPtr CredentialBlob;
        public int Persist;
        public int AttributeCount;
        public IntPtr Attributes;
        public string TargetAlias;
        public string UserName;
    }

    [DllImport("Advapi32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern bool CredWrite([In] ref CREDENTIAL userCredential, [In] uint flags);

    [DllImport("Advapi32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern bool CredRead(string target, int type, int reservedFlag, out IntPtr credentialPtr);

    [DllImport("Advapi32.dll", SetLastError = true)]
    private static extern void CredFree([In] IntPtr cred);

    [DllImport("Advapi32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern bool CredDelete(string target, int type, int flags);

    public static bool SaveSecret(string target, byte[] secret)
    {
        var cred = new CREDENTIAL
        {
            TargetName = target,
            Type = CRED_TYPE_GENERIC,
            Persist = 2, // local machine
            AttributeCount = 0,
            CredentialBlobSize = secret.Length,
            CredentialBlob = Marshal.AllocCoTaskMem(secret.Length),
            UserName = Environment.UserName,
            Comment = "NovaVault master entropy"
        };
        Marshal.Copy(secret, 0, cred.CredentialBlob, secret.Length);
        try
        {
            return CredWrite(ref cred, 0);
        }
        finally
        {
            if (cred.CredentialBlob != IntPtr.Zero)
                Marshal.FreeCoTaskMem(cred.CredentialBlob);
        }
    }

    public static byte[]? LoadSecret(string target)
    {
        if (!CredRead(target, CRED_TYPE_GENERIC, 0, out IntPtr pcred))
            return null;
        try
        {
            var cred = Marshal.PtrToStructure<CREDENTIAL>(pcred);
            if (cred.CredentialBlob == IntPtr.Zero || cred.CredentialBlobSize <= 0)
                return null;
            byte[] data = new byte[cred.CredentialBlobSize];
            Marshal.Copy(cred.CredentialBlob, data, 0, cred.CredentialBlobSize);
            return data;
        }
        finally
        {
            CredFree(pcred);
        }
    }

    public static void DeleteSecret(string target)
    {
        CredDelete(target, CRED_TYPE_GENERIC, 0);
    }
}

