using System;
using System.Runtime.InteropServices;
using System.Text;
using System.Security;

namespace NovaSignalDesktop.Services;

// Windows Hello via CredUI (best-effort prompt). We don't directly access biometric factor; we get a credential and test it.
public static class WindowsHello
{
    [DllImport("Credui.dll", CharSet = CharSet.Unicode)]
    private static extern int CredUIPromptForWindowsCredentials(ref CREDUI_INFO creditUR, int authError, ref uint authPackage, IntPtr InAuthBuffer, uint InAuthBufferSize, out IntPtr refOutAuthBuffer, out uint refOutAuthBufferSize, ref bool fSave, int flags);

    [DllImport("Credui.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern bool CredUnPackAuthenticationBuffer(int dwFlags, IntPtr pAuthBuffer, uint cbAuthBuffer, StringBuilder pszUserName, ref int pcchMaxUserName, StringBuilder pszDomainName, ref int pcchMaxDomainName, StringBuilder pszPassword, ref int pcchMaxPassword);

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    private struct CREDUI_INFO
    {
        public int cbSize;
        public IntPtr hwndParent;
        public string pszMessageText;
        public string pszCaptionText;
        public IntPtr hbmBanner;
    }

    private const int CREDUIWIN_GENERIC = 0x1;
    private const int CRED_PACK_PROTECTED_CREDENTIALS = 0x1;

    public static bool PromptAndUnlock(Func<string, bool> verifyPassword)
    {
        var info = new CREDUI_INFO
        {
            cbSize = Marshal.SizeOf(typeof(CREDUI_INFO)),
            hwndParent = IntPtr.Zero,
            pszCaptionText = "NovaVault",
            pszMessageText = "Use Windows Hello or your password to unlock NovaVault",
            hbmBanner = IntPtr.Zero
        };
        uint package = 0;
        bool save = false;
        IntPtr outCredBuffer;
        uint outCredSize;
        int hr = CredUIPromptForWindowsCredentials(ref info, 0, ref package, IntPtr.Zero, 0, out outCredBuffer, out outCredSize, ref save, CREDUIWIN_GENERIC);
        if (hr != 0) return false;
        try
        {
            int userLen = 512, domainLen = 512, passLen = 512;
            var user = new StringBuilder(userLen);
            var domain = new StringBuilder(domainLen);
            var pass = new StringBuilder(passLen);
            if (!CredUnPackAuthenticationBuffer(CRED_PACK_PROTECTED_CREDENTIALS, outCredBuffer, outCredSize, user, ref userLen, domain, ref domainLen, pass, ref passLen))
                return false;
            return verifyPassword(pass.ToString());
        }
        finally
        {
            if (outCredBuffer != IntPtr.Zero)
                Marshal.FreeCoTaskMem(outCredBuffer);
        }
    }
}

