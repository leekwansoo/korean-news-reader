Options for running PowerShell command

 Option A — Force a specific browser (e.g., Edge)
 @echo off
powershell -Command "Start-Process 'msedge.exe' 'https://youtubepalyer-5ytbbeqqwzsatlgrine6mv.streamlit.app/'"

 Option B — Run silently without opening a PowerShell window
@echo off
powershell -WindowStyle Hidden -Command "Start-Process 'https://youtubepalyer-5ytbbeqqwzsatlgrine6mv.streamlit.app/'"

✔ Option C — Add a delay before opening (useful at startup)

@echo off
timeout /t 10 >nul
powershell -Command "Start-Process 'https://youtubepalyer-5ytbbeqqwzsatlgrine6mv.streamlit.app/'"

Applications for SCHTASKS

## 1. Open your web‑app when you wake up
Let’s say you want your Streamlit Cloud app to open every morning at 7:00.
Batch file: open_streamlit.bat
@echo off
powershell -Command "Start-Process 'https://youtubepalyer-5ytbbeqqwzsatlgrine6mv.streamlit.app/'"


schtasks command
schtasks /create /tn "Morning_Streamlit" /tr "C:\scripts\open_streamlit.bat" /sc daily /st 07:00



## 📬 2. Send an automated email to subscribers at midnight
Windows can’t send email directly, but PowerShell can.
Batch file: send_midnight_email.bat
@echo off
powershell -File "C:\scripts\send_email.ps1"

PowerShell script: send_email.ps1
(You can connect this to Gmail API, SMTP, or a webhook.)
Example using SMTP:
Send-MailMessage -To "subscriber@example.com" -From "you@example.com" -Subject "Daily Update" -Body "Here is your midnight content." -SmtpServer "smtp.gmail.com" -Port 587 -UseSsl -Credential (Get-Credential)


schtasks command
schtasks /create /tn "Midnight_Email" /tr "C:\scripts\send_midnight_email.bat" /sc daily /st 00:00



## ☕ 3. Play “morning coffee” music automatically
You can trigger YouTube, Spotify, or a local MP3.
Open a YouTube playlist
@echo off
powershell -Command "Start-Process 'https://www.youtube.com/watch?v=xxxx'"


schtasks command
schtasks /create /tn "Coffee_Music" /tr "C:\scripts\play_music.bat" /sc daily /st 08:30



## 💡 4. Run something when the computer wakes from sleep
Windows doesn’t have a direct “on wake” trigger, but you can simulate it:
Run every 5 minutes
schtasks /create /tn "Wake_Check" /tr "C:\scripts\run_on_wake.bat" /sc minute /mo 5


Inside your script, check if the last wake time is recent.

## 🔁 5. Run your web‑app every hour
Useful for dashboards or monitoring tools.
schtasks /create /tn "Hourly_Streamlit" /tr "C:\scripts\open_streamlit.bat" /sc hourly



## 🧹 6. Clean temp files every night
A classic automation task.
Batch file:
del /q C:\Windows\Temp\*.*


schtasks:
schtasks /create /tn "Nightly_Cleanup" /tr "C:\scripts\cleanup.bat" /sc daily /st 02:00



## 🧠 7. Run a Python script at a specific time
If you ever want to automate a local script:
Batch file:
@echo off
"C:\Python\python.exe" C:\scripts\my_script.py


schtasks:
schtasks /create /tn "Python_Auto" /tr "C:\scripts\run_python.bat" /sc daily /st 06:00



## 🎛️ 8. Trigger multiple tasks at once
Example: morning routine.
- Open Streamlit app
- Play music
- Open Notion
- Launch your calendar
Batch file:
start "" "https://your-streamlit-app"
start "" "https://youtube.com/playlist"
start "" "C:\Users\you\Notion.lnk"
start "" "outlook.exe"


schtasks:
schtasks /create /tn "Morning_Routine" /tr "C:\scripts\morning_routine.bat" /sc daily /st 07:30



🎯 Want me to build your full automation system?
If you tell me:
- Your wake‑up time
- Your preferred morning music
- Your Streamlit URLs
- Your email sending method
- Any other daily habits
…I can design a complete automation schedule for your day — almost like a personal AI butler running inside Windows.
Just say the word and I’ll map out the whole system for you.


## set schtasks for main.py
schtasks /Create /SC DAILY /TN "RunPythonMain" \
/TR "cmd /c cd C:\Users\user2\Desktop\korean-news-reader && python main.py" /st 07:30

# 로그 파일로 출력 결과를 확인하려면 아래 명령을 사용하세요 (tasklog.txt로 저장됨)
schtasks /Create /SC DAILY /TN "RunPythonMain" \
/TR "cmd /c cd C:\Users\user2\Desktop\korean-news-reader && C:\Users\user2\AppData\Local\Programs\Python\Python310\python.exe main.py > tasklog.txt 2>&1" /st 07:30

# 실행 결과는 작업 폴더의 tasklog.txt 파일에서 확인할 수 있습니다.