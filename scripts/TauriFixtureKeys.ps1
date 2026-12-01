# Synthetic acceptance navigation only. Never retries partial/unknown delivery.
function Initialize-FixtureKeys {
    if ('RigarusFixtureKeys' -as [type]) { return }
    Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class RigarusFixtureKeys {
    [StructLayout(LayoutKind.Sequential)] public struct POINT { public int x,y; }
    [StructLayout(LayoutKind.Sequential)] struct RECT { public int left,top,right,bottom; }
    static POINT? originalPointer;
    [DllImport("user32.dll")] static extern bool GetCursorPos(out POINT point);
    [DllImport("user32.dll")] static extern bool SetCursorPos(int x,int y);
    [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr window,out RECT rect);
    [DllImport("user32.dll")] static extern IntPtr WindowFromPoint(POINT point);
    [DllImport("user32.dll")] static extern IntPtr GetAncestor(IntPtr window,uint flag);
    [StructLayout(LayoutKind.Sequential)] public struct KEYBDINPUT { public ushort vk, scan; public uint flags, time; public UIntPtr extra; }
    [StructLayout(LayoutKind.Explicit, Size=32)] public struct UNION { [FieldOffset(0)] public KEYBDINPUT key; }
    [StructLayout(LayoutKind.Sequential)] public struct INPUT { public uint type; public UNION data; }
    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr w, out uint p);
    [DllImport("user32.dll", SetLastError=true)] static extern uint SendInput(uint n, INPUT[] inputs, int size);
    public static INPUT[] Pack(ushort vk) {
        if (IntPtr.Size != 8 || Marshal.SizeOf(typeof(INPUT)) != 40) throw new InvalidOperationException("Unsupported input ABI");
        if (vk != 0x24 && vk != 0x28 && vk != 0x0d) throw new ArgumentException("Unsupported fixture navigation");
        uint flags = vk == 0x0d ? 0u : 1u;
        var inputs = new INPUT[2];
        inputs[0].type=1; inputs[0].data.key.vk=vk; inputs[0].data.key.flags=flags;
        inputs[1]=inputs[0]; inputs[1].data.key.flags=flags|2u;
        return inputs;
    }
    public static void Send(IntPtr owner, uint pid, ushort vk) {
        uint actual; GetWindowThreadProcessId(owner, out actual);
        if (owner==IntPtr.Zero || pid==0 || actual!=pid || GetForegroundWindow()!=owner) throw new InvalidOperationException("Unowned fixture input");
        var inputs=Pack(vk);
        if (SendInput(2,inputs,Marshal.SizeOf(typeof(INPUT)))!=2) throw new InvalidOperationException("Uncertain fixture input; do not retry");
    }
    public static void ParkPointer(IntPtr owner,uint pid) {
        uint actual;GetWindowThreadProcessId(owner,out actual);
        if(owner==IntPtr.Zero || pid==0 || actual!=pid || GetForegroundWindow()!=owner)throw new InvalidOperationException("Unowned pointer guard");
        RECT rect;POINT current;
        if(!GetWindowRect(owner,out rect) || rect.right-rect.left<100 || rect.bottom-rect.top<100 || !GetCursorPos(out current))throw new InvalidOperationException("Pointer guard geometry unavailable");
        if(!originalPointer.HasValue)originalPointer=current;
        POINT target=new POINT{x=rect.left+20,y=rect.top+12};
        if((current.x!=target.x || current.y!=target.y) && !SetCursorPos(target.x,target.y))throw new InvalidOperationException("Pointer parking failed");
        if(!GetCursorPos(out current) || current.x!=target.x || current.y!=target.y || GetAncestor(WindowFromPoint(current),2)!=owner)throw new InvalidOperationException("Pointer parking not acknowledged in owned window");
    }
    public static void RestorePointer() {
        if(!originalPointer.HasValue)return;
        POINT point=originalPointer.Value;
        if(!SetCursorPos(point.x,point.y))throw new InvalidOperationException("Original pointer restore failed");
        originalPointer=null;
    }
}
"@
}
function Send-FixtureNavigation([string]$Keys) {
    $vk = switch ($Keys) { '{HOME}' {0x24} '{DOWN}' {0x28} '{ENTER}' {0x0d} default {throw 'Unsupported fixture navigation.'} }
    if (-not $script:uiaOwnedHandle -or -not $process) { throw 'Missing exact fixture owner.' }
    [RigarusFixtureKeys]::Send($script:uiaOwnedHandle, [uint32]$process.Id, [uint16]$vk)
}

function Park-FixturePointer {
    [RigarusFixtureKeys]::ParkPointer($script:uiaOwnedHandle, [uint32]$process.Id)
}

function Restore-FixturePointer {
    if ('RigarusFixtureKeys' -as [type]) { [RigarusFixtureKeys]::RestorePointer() }
}
