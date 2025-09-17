using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Security.Principal;

namespace NovaSignalDesktop.Services;

public static class WindowsAuth
{
    private const int LOGON32_LOGON_INTERACTIVE = 2;
    private const int LOGON32_PROVIDER_DEFAULT = 0;

    [DllImport("advapi32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    private static extern bool LogonUser(
        string lpszUsername,
        string lpszDomain,
        string lpszPassword,
        int dwLogonType,
        int dwLogonProvider,
        out IntPtr phToken);

    [DllImport("kernel32.dll", CharSet = CharSet.Auto)]
    private extern static bool CloseHandle(IntPtr handle);

    public static bool VerifyCurrentUserPassword(string password)
    {
        try
        {
            var id = WindowsIdentity.GetCurrent();
            string user = id?.Name ?? Environment.UserName; // DOMAIN\\User or User
            string domain = string.Empty;
            string username = user;
            if (user.Contains("\\"))
            {
                var parts = user.Split('\\');
                domain = parts[0];
                username = parts[1];
            }
            IntPtr token;
            bool ok = LogonUser(username, domain, password, LOGON32_LOGON_INTERACTIVE, LOGON32_PROVIDER_DEFAULT, out token);
            if (ok && token != IntPtr.Zero)
            {
                CloseHandle(token);
                return true;
            }
            return false;
        }
        catch (Exception)
        {
            return false;
        }
    }
}

