# Diagnostic-only owned WinEvent stream. No input, focus or UIA provider calls.
function Initialize-ForemanNativeTrace {
    if ('RigarusForemanNativeTrace' -as [type]) { return }
    Add-Type -TypeDefinition @'
using System;using System.Collections.Generic;using System.Diagnostics;using System.Runtime.InteropServices;using System.Text;using System.Threading;
public sealed class RigarusForemanNativeTrace : IDisposable {
 public sealed class Item {public uint Event,Pid,Thread,NativeTime;public int Object,Child,Left,Top,Right,Bottom,CursorX,CursorY;public long Hwnd,Owner,Root,Foreground,Tick,Qpc,Hit;public string Utc,Class;public bool Visible;}
 [StructLayout(LayoutKind.Sequential)] public struct POINT {public int x,y;}
 [StructLayout(LayoutKind.Sequential)] public struct RECT {public int left,top,right,bottom;}
 [DllImport("user32.dll")] public static extern bool GetCursorPos(out POINT point);
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
 [DllImport("user32.dll")] public static extern IntPtr WindowFromPoint(POINT point);
 [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr window,out RECT rect);
 delegate void Callback(IntPtr hook,uint ev,IntPtr hwnd,int obj,int child,uint thread,uint time);
 [StructLayout(LayoutKind.Sequential)] struct Message {public IntPtr hwnd;public uint message;public UIntPtr w;public IntPtr l;public uint time;public int x,y;public uint more;}
 [DllImport("user32.dll")] static extern IntPtr SetWinEventHook(uint min,uint max,IntPtr module,Callback cb,uint process,uint thread,uint flags);
 [DllImport("user32.dll")] static extern bool UnhookWinEvent(IntPtr hook);
 [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr hwnd,out uint pid);
 [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] static extern IntPtr GetWindow(IntPtr hwnd,uint relation);
 [DllImport("user32.dll")] static extern IntPtr GetAncestor(IntPtr hwnd,uint flag);
 [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr hwnd);
 [DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr hwnd,StringBuilder text,int max);
 [DllImport("user32.dll")] static extern bool PeekMessage(out Message m,IntPtr w,uint min,uint max,uint remove);
 [DllImport("user32.dll")] static extern int GetMessage(out Message m,IntPtr w,uint min,uint max);
 [DllImport("user32.dll")] static extern bool PostThreadMessage(uint thread,uint msg,UIntPtr w,IntPtr l);
 [DllImport("user32.dll")] static extern UIntPtr SetTimer(IntPtr w,UIntPtr id,uint ms,IntPtr cb);
 [DllImport("user32.dll")] static extern bool KillTimer(IntPtr w,UIntPtr id);
 [DllImport("kernel32.dll")] static extern uint GetCurrentThreadId();
 [DllImport("kernel32.dll")] static extern ulong GetTickCount64();
 readonly HashSet<uint> allowed;readonly List<Item> items=new List<Item>();readonly object gate=new object();readonly ManualResetEvent ready=new ManualResetEvent(false);
 readonly Stopwatch clock=Stopwatch.StartNew();readonly Thread worker;Callback callback;IntPtr hook;uint thread;Exception error;bool disposed;public int Dropped;
 public RigarusForemanNativeTrace(IntPtr owner,uint pid,uint[] children) {
  uint actual;GetWindowThreadProcessId(owner,out actual);
  if(owner==IntPtr.Zero || actual!=pid || children==null || children.Length>16)throw new ArgumentException("Owned trace identity required");
  allowed=new HashSet<uint>(children);allowed.Add(pid);worker=new Thread(Run);worker.IsBackground=true;worker.Start();
  if(!ready.WaitOne(3000)){Dispose();throw new TimeoutException("Native observer startup bound");}
  if(error!=null){Dispose();throw new InvalidOperationException("Native observer unavailable",error);}
 }
 void Run(){UIntPtr timer=UIntPtr.Zero;try{
  thread=GetCurrentThreadId();Message m;PeekMessage(out m,IntPtr.Zero,0,0,0);callback=Capture;
  hook=SetWinEventHook(3,0x8005,IntPtr.Zero,callback,0,0,0);if(hook==IntPtr.Zero)throw new InvalidOperationException("WinEvent hook unavailable");
  timer=SetTimer(IntPtr.Zero,UIntPtr.Zero,250,IntPtr.Zero);if(timer==UIntPtr.Zero)throw new InvalidOperationException("Native observer timer unavailable");ready.Set();
  while(GetMessage(out m,IntPtr.Zero,0,0)>0){if(clock.ElapsedMilliseconds>45000)break;}
 }catch(Exception e){error=e;ready.Set();}finally{if(timer!=UIntPtr.Zero)KillTimer(IntPtr.Zero,timer);if(hook!=IntPtr.Zero)UnhookWinEvent(hook);}}
 void Capture(IntPtr unused,uint ev,IntPtr hwnd,int obj,int child,uint tid,uint time){try{
  if(hwnd==IntPtr.Zero || !(ev>=3&&ev<=9 || ev>=0x8000&&ev<=0x8005))return;
  uint pid;GetWindowThreadProcessId(hwnd,out pid);if(!allowed.Contains(pid))return;
  var text=new StringBuilder(128);GetClassName(hwnd,text,128);
  RECT rect;GetWindowRect(hwnd,out rect);POINT cursor;GetCursorPos(out cursor);
  var row=new Item{Event=ev,Pid=pid,Thread=tid,NativeTime=time,Object=obj,Child=child,Hwnd=hwnd.ToInt64(),Owner=GetWindow(hwnd,4).ToInt64(),
   Root=GetAncestor(hwnd,2).ToInt64(),Foreground=GetForegroundWindow().ToInt64(),Tick=(long)GetTickCount64(),Qpc=Stopwatch.GetTimestamp(),Utc=DateTime.UtcNow.ToString("o"),Class=text.ToString(),Visible=IsWindowVisible(hwnd),
   Left=rect.left,Top=rect.top,Right=rect.right,Bottom=rect.bottom,CursorX=cursor.x,CursorY=cursor.y,Hit=WindowFromPoint(cursor).ToInt64()};
  lock(gate){if(disposed||clock.ElapsedMilliseconds>45000||items.Count>=512){Dropped++;return;}items.Add(row);}
 }catch{lock(gate){Dropped++;}}}
 public Item[] Drain(){lock(gate){var result=items.ToArray();items.Clear();return result;}}
 public void Dispose(){lock(gate){if(disposed)return;disposed=true;}if(thread!=0)PostThreadMessage(thread,0x12,UIntPtr.Zero,IntPtr.Zero);if(worker.IsAlive&&!worker.Join(3000))throw new TimeoutException("Native observer stop bound");}
}
'@
}
