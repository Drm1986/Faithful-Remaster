Option Explicit
Dim shell, fso, dir, bat
Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
dir = fso.GetParentFolderName(WScript.ScriptFullName)
bat = dir & "\run_gui_hidden.bat"
shell.CurrentDirectory = dir
shell.Run """" & bat & """", 0, False
