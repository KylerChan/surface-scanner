from concurrent.futures import ThreadPoolExecutor
import requests as r  # type: ignore
import time as t
import os as o
import random as ra
import colorama as clt # type: ignore
from pathlib import Path
from colorama import init, Fore, Back, Style, just_fix_windows_console # type: ignore
import datetime as dt

results_dir = Path("results")
results_dir.mkdir(exist_ok=True)

just_fix_windows_console()
init()

now = dt.datetime.now()
day = now.day

if 10 <= day % 100 <= 20:
    suffix = "th"
else:
    suffix = {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")

time_of_execution = now.strftime(f"{day}{suffix} %B, %Y @ %H:%M:%S")

HTTP_STATUS_CODES = {
    100: "Continue",
    101: "Switching Protocols",
    102: "Processing",
    103: "Early Hints",
    200: "OK",
    201: "Created",
    202: "Accepted",
    203: "Non-Authoritative Information",
    204: "No Content",
    205: "Reset Content",
    206: "Partial Content",
    207: "Multi-Status",
    208: "Already Reported",
    226: "IM Used",
    300: "Multiple Choices",
    301: "Moved Permanently",
    302: "Found",
    303: "See Other",
    304: "Not Modified",
    305: "Use Proxy",
    306: "Switch Proxy",
    307: "Temporary Redirect",
    308: "Permanent Redirect",
    400: "Bad Request",
    401: "Unauthorized",
    402: "Payment Required",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    406: "Not Acceptable",
    407: "Proxy Authentication Required",
    408: "Request Timeout",
    409: "Conflict",
    410: "Gone",
    411: "Length Required",
    412: "Precondition Failed",
    413: "Content Too Large",
    414: "URI Too Long",
    415: "Unsupported Media Type",
    416: "Range Not Satisfiable",
    417: "Expectation Failed",
    418: "I'm a teapot",
    421: "Misdirected Request",
    422: "Unprocessable Content",
    423: "Locked",
    424: "Failed Dependency",
    425: "Too Early",
    426: "Upgrade Required",
    428: "Precondition Required",
    429: "Too Many Requests",
    431: "Request Header Fields Too Large",
    451: "Unavailable For Legal Reasons",
    500: "Internal Server Error",
    501: "Not Implemented",
    502: "Bad Gateway",
    503: "Service Unavailable",
    504: "Gateway Timeout",
    505: "HTTP Version Not Supported",
    506: "Variant Also Negotiates",
    507: "Insufficient Storage",
    508: "Loop Detected",
    510: "Not Extended",
    511: "Network Authentication Required",
    440: "Login Time-out",
    449: "Retry With",
    450: "Blocked by Windows Parental Controls",
    444: "No Response",
    494: "Request Header Too Large",
    495: "SSL Certificate Error",
    496: "SSL Certificate Required",
    497: "HTTP Request Sent to HTTPS Port",
    499: "Client Closed Request",
    520: "Web Server Returned an Unknown Error",
    521: "Web Server Is Down",
    522: "Connection Timed Out",
    523: "Origin Is Unreachable",
    524: "A Timeout Occurred",
    525: "SSL Handshake Failed",
    526: "Invalid SSL Certificate",
    527: "Railgun Error",
    530: "Origin DNS Error",
    218: "This Is Fine",
    419: "Page Expired",
    420: "Method Failure / Enhance Your Calm",
    430: "Request Header Fields Too Large",
    460: "Client Closed Connection Prematurely",
    463: "Too Many Forwarded IP Addresses",
    464: "Incompatible Protocol",
    498: "Invalid Token",
    509: "Bandwidth Limit Exceeded",
    529: "Site Is Overloaded",
    561: "Unauthorized",
    598: "Network Read Timeout Error",
    599: "Network Connect Timeout Error",
}

# Order of sequence: Desktop UA, Phone UA, Bot UA
user_agents = ['Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36', 'Mozilla/5.0 (Linux; Android 14; Pixel 8 Pro) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36', 'Mozilla/5.0 (compatible; ExampleBot/1.0; +https://example.com/bot)']

# List of endpoints wanting to get targeted by the scanner
list_of_endpoints = ["/", "/home", "/about", "/contact", "/login", "/logout", "/register", "/signup", "/dashboard", "/profile", "/settings", "/admin", "/api", "/api/v1", "/api/v1/users", "/api/v1/auth", "/api/v1/login", "/api/v1/register", "/api/v1/data", "/docs", "/swagger", "/health", "/status", "/robots.txt", "/sitemap.xml"]

# ------------------------------------------------------------
# Function section

minimum_delay = 0.3
maximum_delay = 3.0
current_delay = 0.8

def updateDelay(current_delay, status_code, failed_request=False):
    change = 0

    if failed_request:
        change = 0.5
    elif status_code == 429:
        change = 1
    elif status_code >= 500:
        change = 0.5
    elif status_code == 200:
        change = -0.1

    random_factor = ra.uniform(0.9, 1.1)
    new_delay = (current_delay + change) * random_factor

    if new_delay < minimum_delay:
        new_delay = minimum_delay
    elif new_delay > maximum_delay:
        new_delay = maximum_delay

    return new_delay

def sendRequestTypePhone(website, endpoint):
    global current_delay
    
    HEADERS = {
        "User-Agent": user_agents[1],
        "Origin": "surface-scanner"
    }
    
    try:
        t.sleep(current_delay)
        res = r.get(f"{website}{endpoint}", headers=HEADERS, timeout=8)
        current_delay = updateDelay(current_delay, res.status_code)
        return res.status_code
    except r.exceptions.RequestException:
        current_delay = updateDelay(current_delay, 0, True)
        return "ERR"

def sendRequestTypeDesktop(website, endpoint):
    global current_delay
    
    HEADERS = {
        "User-Agent": user_agents[0],
        "Origin": "surface-scanner"
    }
    
    try:
        t.sleep(current_delay)
        res = r.get(f"{website}{endpoint}", headers=HEADERS, timeout=8)
        current_delay = updateDelay(current_delay, res.status_code)
        return res.status_code
    except r.exceptions.RequestException:
        current_delay = updateDelay(current_delay, 0, True)
        return "ERR"

def sendRequestTypeBot(website, endpoint):
    global current_delay
    
    HEADERS = {
        "User-Agent": user_agents[2],
        "Origin": "surface-scanner"
    }
    
    try:
        t.sleep(current_delay)
        res = r.get(f"{website}{endpoint}", headers=HEADERS, timeout=8)
        current_delay = updateDelay(current_delay, res.status_code)
        return res.status_code
    except r.exceptions.RequestException:
        current_delay = updateDelay(current_delay, 0, True)
        return "ERR"

# ------------------------------------------------------------
# Flow section

"""
User flow should be:
    - Ask URL to check
    - Ask for filename to save results
    - For every single endpoint, run:
        - sendRequestTypePhone()
        - sendRequestTypeDesktop()
        - sendRequestTypeBot()
        - Store inside a .txt file
        
    - Once finished, store inside /results of the project directory
        - Inside the report, it should look like:
        
    ```
    [REPORT]
    [REPORT]
    [REPORT]
    [REPORT]
    [REPORT]
    
    --
    
    [GENERAL_INFORMATION]
    [TIME, DATE]
    [LINK TO GITHUB FOR BRANDING]
   
    ```
"""

print("What is the URL you want to check results from? (e.g. https://example.com)")
website = input(Fore.GREEN + "> ")

print(Fore.WHITE + " ")

print("What do you want to name the output file? (just type the name of the file, not the entire filepath, for example 'check', not 'check.txt')")
file_name = input(Fore.GREEN + "> ")

start = t.time()

for endpoint in list_of_endpoints:
    condition = ''
    phone_reply = sendRequestTypePhone(website, endpoint)
    desktop_reply = sendRequestTypeDesktop(website, endpoint)
    bot_reply = sendRequestTypeBot(website, endpoint)
    
    if phone_reply == desktop_reply == bot_reply:
        condition = 'no_anomaly'
    else:
        condition = 'treated_differently'
    
    print(Fore.WHITE + " ")
    
    print(f"[surface-scanner] {endpoint}:")
    print(f"Condition: {condition}")
    # print(f"    - Phone User Agent: {phone_reply}")
    # print(f"    - Desktop User Agent: {desktop_reply}")
    # print(f"    - Bot User Agent: {bot_reply}")
    
    if str(phone_reply).startswith("1"):
        print(f"    - Phone User Agent: {phone_reply}")
    elif str(phone_reply).startswith("2"): 
        print(f"    - Phone User Agent: {Fore.GREEN + str(phone_reply) + Fore.WHITE}")
    elif str(phone_reply).startswith("3"):
        print(f"    - Phone User Agent: {Fore.YELLOW + str(phone_reply) + Fore.WHITE}")
    elif str(phone_reply).startswith("4"):
        print(f"    - Phone User Agent: {Fore.RED + str(phone_reply) + Fore.WHITE}")
    elif str(phone_reply).startswith("5"):
        print(f"    - Phone User Agent: {Fore.MAGENTA + str(phone_reply) + Fore.WHITE}")

    if str(desktop_reply).startswith("1"):
        print(f"    - Desktop User Agent: {desktop_reply}")
    elif str(desktop_reply).startswith("2"): 
        print(f"    - Desktop User Agent: {Fore.GREEN + str(desktop_reply) + Fore.WHITE}")
    elif str(desktop_reply).startswith("3"):
        print(f"    - Desktop User Agent: {Fore.YELLOW + str(desktop_reply) + Fore.WHITE}")
    elif str(desktop_reply).startswith("4"):
        print(f"    - Desktop User Agent: {Fore.RED + str(desktop_reply) + Fore.WHITE}")
    elif str(desktop_reply).startswith("5"):
        print(f"    - Desktop User Agent: {Fore.MAGENTA + str(desktop_reply) + Fore.WHITE}")

    if str(bot_reply).startswith("1"):
        print(f"    - Bot User Agent: {bot_reply}")
    elif str(bot_reply).startswith("2"): 
        print(f"    - Bot User Agent: {Fore.GREEN + str(bot_reply) + Fore.WHITE}")
    elif str(bot_reply).startswith("3"):
        print(f"    - Bot User Agent: {Fore.YELLOW + str(bot_reply) + Fore.WHITE}")
    elif str(bot_reply).startswith("4"):
        print(f"    - Bot User Agent: {Fore.RED + str(bot_reply) + Fore.WHITE}")
    elif str(bot_reply).startswith("5"):
        print(f"    - Bot User Agent: {Fore.MAGENTA + str(bot_reply) + Fore.WHITE}")

end = t.time()
length = round((end - start), 2)

print(f"[surface-scanner] Time taken for this entire program to run: {Fore.GREEN + str(length)}s" + Fore.WHITE)
print(f"[surface-scanner] Saving to /results/{file_name}.txt, please give us a second...")
print(f"[surface-scanner] Please note that as this is a .txt file, it will lose all color!")


output_file = results_dir / f"{file_name}.txt"

with open(output_file, "w", encoding="utf-8") as file:
    file.write("")

for endpoint in list_of_endpoints:
    condition = ''

    phone_reply = sendRequestTypePhone(website, endpoint)
    desktop_reply = sendRequestTypeDesktop(website, endpoint)
    bot_reply = sendRequestTypeBot(website, endpoint)

    if phone_reply == desktop_reply == bot_reply:
        condition = 'no_anomaly'
    else:
        condition = 'treated_differently'

    print(Fore.WHITE + " ")
    
    print(f"[surface-scanner] {endpoint}:")
    print(f"Condition: {condition}")

    with open(output_file, "a", encoding="utf-8") as file:
        file.write(f"[surface-scanner] {endpoint}:\n")
        file.write(f"Condition: {condition}\n")
        file.write(f"    - Phone User Agent: {phone_reply}\n")
        file.write(f"    - Desktop User Agent: {desktop_reply}\n")
        file.write(f"    - Bot User Agent: {bot_reply}\n")
        file.write("\n")