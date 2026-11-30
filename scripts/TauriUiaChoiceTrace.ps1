# Opt-in, read-only observer for an owned synthetic native choice. No key injection.
function Initialize-UiaChoiceTrace {
    if ('RigarusChoiceTrace' -as [type]) { return }
    Add-Type -ReferencedAssemblies UIAutomationClient, UIAutomationTypes, WindowsBase -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Windows.Automation;
public sealed class RigarusChoiceTrace : IDisposable {
 public sealed class Item {
  public string Utc,Property,Value; public long ElapsedMs,Foreground;
 }
 [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h,out uint p);
 readonly Queue<Item> items=new Queue<Item>(); readonly object sync=new object();
 readonly Stopwatch clock=Stopwatch.StartNew(); readonly AutomationElement target;
 readonly AutomationPropertyChangedEventHandler handler;
 bool disposed; public int Dropped; public readonly long Owner; public readonly string TargetId;
 public RigarusChoiceTrace(AutomationElement element,IntPtr owner,int processId,string targetId) {
  uint pid; GetWindowThreadProcessId(owner,out pid);
  if(owner==IntPtr.Zero || pid!=processId || element.Current.AutomationId!=targetId)
   throw new InvalidOperationException("Choice observer owner mismatch.");
  target=element;Owner=owner.ToInt64();TargetId=targetId;handler=Changed;
  Automation.AddAutomationPropertyChangedEventHandler(target,TreeScope.Subtree,handler,
   ValuePattern.ValueProperty,ExpandCollapsePattern.ExpandCollapseStateProperty,
   AutomationElement.HasKeyboardFocusProperty,AutomationElement.IsEnabledProperty,
   SelectionItemPattern.IsSelectedProperty);
 }
 void Changed(object sender,AutomationPropertyChangedEventArgs e) {
  // No provider reads in this callback: preserve ordering without callback re-entry.
  string text=Convert.ToString(e.NewValue);if(text!=null&&text.Length>500)text=text.Substring(0,500);
  lock(sync){if(disposed||clock.ElapsedMilliseconds>45000||items.Count>=256){Dropped++;return;}
   items.Enqueue(new Item{Utc=DateTime.UtcNow.ToString("o"),ElapsedMs=clock.ElapsedMilliseconds,
    Property=e.Property.ProgrammaticName,Value=text,Foreground=GetForegroundWindow().ToInt64()});}
 }
 public Item[] Drain(){lock(sync){Item[] result=items.ToArray();items.Clear();return result;}}
 public void Dispose(){lock(sync){if(disposed)return;disposed=true;}
  Automation.RemoveAutomationPropertyChangedEventHandler(target,handler);
 }
}
'@
}

function Write-UiaChoiceTraceEvents($Trace, [string]$Boundary) {
    if (-not $Trace) { return }
    foreach ($item in $Trace.Drain()) {
        Write-UiaDiagnostic 'choice-property-event' ([ordered]@{
            boundary = $Boundary; owner = $Trace.Owner; targetId = $Trace.TargetId
            eventUtc = $item.Utc; elapsedMs = $item.ElapsedMs
            property = $item.Property; value = Protect-UiaDiagnosticText $item.Value
            foreground = $item.Foreground
        })
    }
}

function Write-UiaProjectBoundary([string]$Stage, $Window, $Control, $Timer) {
    Write-UiaChoiceState $Stage $Window $Control 'working-owner' $Timer -OmitChildren
    $context = [ordered]@{ owner = 'working-owner'; stage = $Stage }
    foreach ($id in @('working-scope', 'working-date')) {
        try {
            $c = [Windows.Automation.PropertyCondition]::new(
                [Windows.Automation.AutomationElement]::AutomationIdProperty, $id)
            $context[$id] = Get-UiaElementSnapshot ($Window.FindFirst([Windows.Automation.TreeScope]::Descendants, $c))
        }
        catch { $context[$id] = @{ error = @(Get-UiaExceptionChain $_.Exception) } }
    }
    Write-UiaDiagnostic 'project-context' $context
}
