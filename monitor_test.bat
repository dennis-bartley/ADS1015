@echo off
set SCRIPT_PATH=C:\usr\bin\python\monitor\
::set SCRIPT_PATH=C:\code\cis_host_auto\win32\python\DHCP\
set SCRIPT_INPUT=C:\usr\dat\
set SCRIPT_OUTPUT=c:\usr\output\monitor\
call c:\usr\env\lib_prod.bat
call C:\usr\env\arp.bat
call C:\usr\env\oracle.bat
call C:\usr\env\ldap_auto.bat
call c:\usr\env\ihw_prod.bat
call c:\usr\env\cha-dev-prod.bat
@echo on
:: python %SCRIPT_PATH%monitor.py -i %SCRIPT_INPUT%monitor-additions.csv -o %SCRIPT_OUTPUT% -l
c:\python25\python.exe %SCRIPT_PATH%monitor.py -i %SCRIPT_INPUT%monitor-additions.csv -o %SCRIPT_OUTPUT% %1  -e prod > logs\monitor.log
:: python %SCRIPT_PATH%monitor.py -i %SCRIPT_INPUT%monitor-additions.csv -o %SCRIPT_OUTPUT% %1 -e prod
