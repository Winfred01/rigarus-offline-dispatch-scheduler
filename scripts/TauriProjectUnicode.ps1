function Initialize-ProjectUnicodeInput {
    if ('RigarusProjectUnicode' -as [type]) { return }
    Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
public static class RigarusProjectUnicode {
 [StructLayout(LayoutKind.Sequential)] public struct Keyboard { public ushort vk,scan; public uint flags,time; public UIntPtr extra; }
 [StructLayout(LayoutKind.Explicit,Size=32)] public struct Union { [FieldOffset(0)] public Keyboard keyboard; }
 [StructLayout(LayoutKind.Sequential)] public struct Input { public uint type; public Union data; }
 [DllImport("user32.dll",SetLastError=true)] static extern uint SendInput(uint count,Input[] inputs,int size);
 [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h,out uint pid);
 [DllImport("user32.dll")] public static extern IntPtr GetKeyboardLayout(uint thread);
 public static Input[] Packets(string text) {
  if(IntPtr.Size!=8)throw new PlatformNotSupportedException("Synthetic native input requires Windows x64");
  if(text!="SYN-14-UI")throw new ArgumentException("Only exact synthetic Project text is supported");
  Input[] result=new Input[text.Length*2];
  for(int i=0;i<text.Length;i++){
   result[i*2]=new Input{type=1,data=new Union{keyboard=new Keyboard{scan=text[i],flags=4}}};
   result[i*2+1]=new Input{type=1,data=new Union{keyboard=new Keyboard{scan=text[i],flags=6}}};
  }
  return result;
 }
 public static void Send(IntPtr owner,int pid,string text) {
  uint actual;GetWindowThreadProcessId(owner,out actual);
  if(owner==IntPtr.Zero || actual!=pid || GetForegroundWindow()!=owner)throw new InvalidOperationException("Project input requires exact owned foreground");
  Input[] inputs=Packets(text);
  uint sent=SendInput((uint)inputs.Length,inputs,Marshal.SizeOf(typeof(Input)));
  RequireComplete(sent,inputs.Length,Marshal.GetLastWin32Error());
 }
 public static void RequireComplete(uint sent,int expected,int error) {
  if(sent!=expected)throw new Win32Exception(error,"Incomplete synthetic Unicode input; never resend uncertain text");
 }
}
'@
}
