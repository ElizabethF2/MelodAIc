#SingleInstance, Force

playlist_name := "AI Picks"

Sleep 20000

; Start Browser
run "https://google.com"
Sleep 18000

; Iterate through songs
Loop, %A_ScriptDir%\new_songs\*.mp4, 1
{
  Tooltip %A_LoopFileName%
  RegExMatch(A_LoopFileName, "^[A-Za-z0-9\-_]+\s", id) ; Get video ID of song

  ; Open video
  Send ^l
  Sleep 2000
  Send https://youtube.com/watch?v=
  Sleep 1000
  Send %id%
  Sleep 1000
  Send {enter}
  Sleep 14000

  ; Click "Add to"
  Send ^l
  Sleep 2000
  Send javascript:setTimeout(function(){{}document.querySelector('.addto-button').click(){}},1200)
  Send {enter}
  Sleep 3000

  ; Select the playlist and add
  Send %playlist_name%
  Sleep 3000
  Send {enter}
  Sleep 2000
}

; Close the browser
Send ^w
exitapp

`::exitapp
