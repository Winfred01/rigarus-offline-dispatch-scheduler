# Opt-in synthetic diagnosis only. Never suppress/modify input or read other
# windows. No hook is created merely by loading this file.
function Initialize-OwnedInputTrace {
    if ('RigarusOwnedInputTrace' -as [type]) { return }
    Add-Type -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Threading;
public sealed class RigarusOwnedInputTrace : IDisposable {
 public sealed class Item { public long Ms,Hwnd,Layout; public uint Message,Vk,Scan,Flags,NativeTime; public bool Shift,Control,Alt; }
 [StructLayout(LayoutKind.Sequential)] struct Keyboard { public uint vk,scan,flags,time; public UIntPtr extra; }
 [StructLayout(LayoutKind.Sequential)] struct Message { public IntPtr hwnd;public uint message;public UIntPtr w;public IntPtr l;public uint time;public int x,y;public uint more; }
 delegate IntPtr Callback(int code,IntPtr w,IntPtr l);
 [DllImport("user32.dll",SetLastError=true)] static extern IntPtr SetWindowsHookEx(int id,Callback cb,IntPtr module,uint thread);
 [DllImport("user32.dll")] static extern bool UnhookWindowsHookEx(IntPtr hook);
 [DllImport("user32.dll")] static extern IntPtr CallNextHookEx(IntPtr h,int code,IntPtr w,IntPtr l);
 [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr hwnd,out uint pid);
 [DllImport("user32.dll")] static extern IntPtr GetKeyboardLayout(uint thread);
 [DllImport("user32.dll")] static extern short GetAsyncKeyState(int key);
 [DllImport("user32.dll")] static extern int GetMessage(out Message message,IntPtr window,uint min,uint max);
 [DllImport("user32.dll")] static extern bool PeekMessage(out Message message,IntPtr window,uint min,uint max,uint remove);
 [DllImport("user32.dll")] static extern bool PostThreadMessage(uint thread,uint message,UIntPtr w,IntPtr l);
 [DllImport("user32.dll")] static extern UIntPtr SetTimer(IntPtr window,UIntPtr id,uint ms,IntPtr callback);
 [DllImport("user32.dll")] static extern bool KillTimer(IntPtr window,UIntPtr id);
 [DllImport("kernel32.dll")] static extern uint GetCurrentThreadId();
 [DllImport("kernel32.dll",CharSet=CharSet.Auto)] static extern IntPtr GetModuleHandle(string module);
 readonly IntPtr owner;readonly uint pid;readonly object gate=new object();
 readonly List<Item> items=new List<Item>();readonly Stopwatch clock=Stopwatch.StartNew();
 readonly ManualResetEvent ready=new ManualResetEvent(false);readonly Thread worker;
 Callback callback;IntPtr hook;uint thread;Exception error;bool disposed;
 public int Dropped;public RigarusOwnedInputTrace(IntPtr owner,int pid) {
  uint actual;GetWindowThreadProcessId(owner,out actual);
  if(owner==IntPtr.Zero || actual!=pid)throw new InvalidOperationException("Owned input HWND/PID mismatch");
  this.owner=owner;this.pid=(uint)pid;
  worker=new Thread(Run);worker.IsBackground=true;worker.Start();
  if(!ready.WaitOne(3000)){Dispose();throw new TimeoutException("Owned input observer startup deadline");}
  if(error!=null){Dispose();throw new InvalidOperationException("Owned input observer unavailable",error);}
 }
 void Run() {
  UIntPtr timer=UIntPtr.Zero;
  try {
   thread=GetCurrentThreadId();Message message;PeekMessage(out message,IntPtr.Zero,0,0,0);
   callback=Observe;hook=SetWindowsHookEx(13,callback,GetModuleHandle(null),0);
   if(hook==IntPtr.Zero)throw new Win32Exception(Marshal.GetLastWin32Error());
   timer=SetTimer(IntPtr.Zero,UIntPtr.Zero,250,IntPtr.Zero);
   if(timer==UIntPtr.Zero)throw new Win32Exception(Marshal.GetLastWin32Error());
   ready.Set();
   while(GetMessage(out message,IntPtr.Zero,0,0)>0){if(clock.ElapsedMilliseconds>45000)break;}
  }catch(Exception e){error=e;ready.Set();}
  finally{if(timer!=UIntPtr.Zero)KillTimer(IntPtr.Zero,timer);if(hook!=IntPtr.Zero)UnhookWindowsHookEx(hook);hook=IntPtr.Zero;}
 }
 IntPtr Observe(int code,IntPtr w,IntPtr l) {
  try {
   if(code>=0 && clock.ElapsedMilliseconds<=45000) {
    IntPtr foreground=GetForegroundWindow();uint actual;uint tid=GetWindowThreadProcessId(foreground,out actual);
    if(foreground==owner && actual==pid) {
     Keyboard k=(Keyboard)Marshal.PtrToStructure(l,typeof(Keyboard));
     lock(gate){if(items.Count<128)items.Add(new Item{Ms=clock.ElapsedMilliseconds,Hwnd=foreground.ToInt64(),Layout=GetKeyboardLayout(tid).ToInt64(),
       Message=(uint)w.ToInt64(),Vk=k.vk,Scan=k.scan,Flags=k.flags,NativeTime=k.time,
       Shift=(GetAsyncKeyState(16)&0x8000)!=0,Control=(GetAsyncKeyState(17)&0x8000)!=0,Alt=(GetAsyncKeyState(18)&0x8000)!=0});else Dropped++;}
    }
   }
  }catch{lock(gate){Dropped++;}}
  return CallNextHookEx(hook,code,w,l);
 }
 public Item[] Drain(){lock(gate){Item[] result=items.ToArray();items.Clear();return result;}}
 public void Dispose(){lock(gate){if(disposed)return;disposed=true;}
  if(thread!=0)PostThreadMessage(thread,0x12,UIntPtr.Zero,IntPtr.Zero);
  if(worker!=null && worker.IsAlive && !worker.Join(3000))throw new TimeoutException("Owned input observer shutdown deadline");
 }
}
'@
}

function Write-OwnedInputTrace($Trace) {
    if (-not $Trace) { return }
    foreach ($event in $Trace.Drain()) {
        Write-UiaDiagnostic 'owned-os-key' @{ owner = 'working-owner'; elapsedMs = $event.Ms
            hwnd = $event.Hwnd; keyboardLayout = $event.Layout; message = $event.Message
            vk = $event.Vk; scan = $event.Scan; flags = $event.Flags; nativeTime = $event.NativeTime
            shift = $event.Shift; control = $event.Control; alt = $event.Alt }
    }
}
