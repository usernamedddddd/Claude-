using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using Microsoft.Win32;

namespace InputDelay;

/// <summary>Everything here is a documented per-user Windows setting. No drivers, hooks or injected input.</summary>
public sealed unsafe class WindowsSystem : ISystem
{
    const int SaveAndNotify = 3; // SPIF_UPDATEINIFILE | SPIF_SENDCHANGE

    [DllImport("user32.dll", SetLastError = true, EntryPoint = "SystemParametersInfoW")]
    static extern int Spi(uint action, uint param, void* data, uint flags);
    [DllImport("powrprof.dll")]
    static extern uint PowerGetActiveScheme(nint root, out nint scheme);
    [DllImport("powrprof.dll")]
    static extern uint PowerSetActiveScheme(nint root, in Guid scheme);
    [DllImport("powrprof.dll")]
    static extern uint PowerReadACValueIndex(nint root, in Guid scheme, in Guid group, in Guid setting, out uint value);
    [DllImport("powrprof.dll")]
    static extern uint PowerWriteACValueIndex(nint root, in Guid scheme, in Guid group, in Guid setting, uint value);
    [DllImport("kernel32.dll")]
    static extern nint LocalFree(nint mem);

    static readonly Guid UsbGroup = new("2a737441-1930-4402-8d77-b2bebba308a3");
    static readonly Guid UsbSuspend = new("48e6b7a6-50f5-4782-a5d4-53bb8f07e226");

    [StructLayout(LayoutKind.Sequential)]
    struct FilterKeys { public uint Size, Flags, Wait, Delay, Repeat, Bounce; }

    static void Call(uint action, uint param, void* data, uint flags = 0)
    {
        if (Spi(action, param, data, flags) == 0) throw new Win32Exception();
    }

    static void CheckPower(uint error)
    {
        if (error == 5) throw new InvalidOperationException("Windows blocked this. Right-click the app and choose Run as administrator.");
        if (error != 0) throw new NotSupportedException("This PC doesn't offer it");
    }

    public int? GetDword(string key, string name)
    {
        using var k = Registry.CurrentUser.OpenSubKey(key);
        return k?.GetValue(name) as int?;
    }

    public void SetDword(string key, string name, int? value) => Set(key, name, value, RegistryValueKind.DWord);

    public string? GetText(string key, string name)
    {
        using var k = Registry.CurrentUser.OpenSubKey(key);
        return k?.GetValue(name) as string;
    }

    public void SetText(string key, string name, string? value) => Set(key, name, value, RegistryValueKind.String);

    static void Set(string key, string name, object? value, RegistryValueKind kind)
    {
        using var k = Registry.CurrentUser.CreateSubKey(key);
        if (value is null) k.DeleteValue(name, throwOnMissingValue: false);
        else k.SetValue(name, value, kind);
    }

    public int[] GetMouse()
    {
        var v = new int[3];
        fixed (int* p = v) Call(0x03, 0, p);
        return v;
    }

    public void SetMouse(int[] v)
    {
        if (v.Length != 3) throw new ArgumentException("Expected 3 values");
        fixed (int* p = v) Call(0x04, 0, p, SaveAndNotify);
    }

    static FilterKeys ReadFilter()
    {
        var f = new FilterKeys { Size = (uint)sizeof(FilterKeys) };
        Call(0x32, f.Size, &f);
        return f;
    }

    public bool GetFilterKeys() => (ReadFilter().Flags & 1) != 0;

    public void SetFilterKeys(bool on)
    {
        var f = ReadFilter();
        f.Flags = on ? f.Flags | 1 : f.Flags & ~1u;
        Call(0x33, f.Size, &f, SaveAndNotify);
    }

    static int ReadInt(uint action)
    {
        int v = 0;
        Call(action, 0, &v);
        return v;
    }

    public int GetKeyboardDelay() => ReadInt(0x16);
    public void SetKeyboardDelay(int step) => Call(0x17, (uint)step, null, SaveAndNotify);
    public int GetKeyboardSpeed() => ReadInt(0x0A);
    public void SetKeyboardSpeed(int step) => Call(0x0B, (uint)step, null, SaveAndNotify);

    public Guid GetPowerPlan()
    {
        CheckPower(PowerGetActiveScheme(0, out var p));
        try { return Marshal.PtrToStructure<Guid>(p); }
        finally { LocalFree(p); }
    }

    public int GetUsbSuspend(Guid plan)
    {
        CheckPower(PowerReadACValueIndex(0, plan, UsbGroup, UsbSuspend, out var v));
        return (int)v;
    }

    public void SetUsbSuspend(Guid plan, int value)
    {
        CheckPower(PowerWriteACValueIndex(0, plan, UsbGroup, UsbSuspend, (uint)value));
        // A changed plan takes effect only when it is activated again.
        if (plan == GetPowerPlan()) CheckPower(PowerSetActiveScheme(0, plan));
    }

    public bool IsWindows11 => OperatingSystem.IsWindowsVersionAtLeast(10, 0, 22000);
}
