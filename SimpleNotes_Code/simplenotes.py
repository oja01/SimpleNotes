'''
SimpleNotes: Intuit your notetaking
Version: 1.0.0
Date: August 22

TODO:
    Task 1: create the foundational items: a fuction to recognize dates, a function to save, a function to welcome, and a function to close
        - autotitle will use the first five words, excluding articles
        - save (when saving, you don't want to accidently overwrite a file the user already has, so ensure to avoid duplicate naming)
        - welcome
        - close
    Task 2: allow the user to write and save their info
    Task 3: calendar
    Task 4: go wild

    Things to learn:
    - fonts and formatting?
    - create a dedicated simplenotes folder on-device?
'''

import datetime
import time
import sys
import csv
from fastapi import FastAPI
from rich import print
import os
from dateparser.search import search_dates
import matplotlib.pyplot as plt
from spellchecker import SpellChecker
#pip install pyspellchecker
# IS THERE AN AUTOCORRECT LIBRARY??
# add emojis (this is getting long)

width = 75

def type_print(text):
    for character in text:
        sys.stdout.write(character)
        sys.stdout.flush()
        time.sleep(0.05) # change speed to 0.075 when running fr
    print()

def welcome():

    print("=".center(width, "="))
    type_print("SimpleNotes v1.0 ©️ 2026 | by Olukayode A.".center(width))
    print("=".center(width, "="))
    type_print("Welcome to SimpleNotes, a powerful and intuitive space for your ideas.\n")
    write()

def autotitle(fullnote: str) -> str: # autotitle intelligently suggests a title for the saved file
    words = fullnote.split() # makes into list
    wordcount = len(words) # use for word count eventually
    illegalchars = "!@#$%^&*()[]{};:,./<>?\|`~-=_+"
    stopwords = ["a", "an", "the", "is", "are", "of", "and"]
    cleanstring = ""

    for char in fullnote:
        if char not in illegalchars:
            cleanstring += char

    all = cleanstring.split()
    final = []

    for word in all:
        if word.lower() not in stopwords:
            final.append(word)

    shorttitle = final[:5]
    if(len(shorttitle) == 0):
        return "mythoughts.smpl"

    return "_".join(shorttitle) + ".smpl" # titles the note


# Now it accepts two distinct arguments
def saveandclose(filename, text):
    # We completely removed the autotitle line from here!

    save_directory = os.path.expanduser("~/simplenotes/")
    full_file_path = os.path.join(save_directory, filename)

    with open(full_file_path, "w") as file:
        file.write(text)

    print("Your thoughts have been saved to your device ☁️ ") # search Finder

def write(): # change or create a welcome function at some point that integrates the calendar aspect eventually
    #print("=".center(width, "="))
    left_right_width = round((width / 2) - 4) # -4 due to the length of the String "Notes"
    type_print("=".center(left_right_width, "=") + " Notes " + "=".center(left_right_width, "="))
    #print("=".center(width, "="))

    cal_lim = 1
    if (cal_lim == 1): # does python have ternary and would that be at all useful?
        event = "event"
    else:
        event = "events"

    bad_times = ["unspecified", "Unspecified time", "Unspecified", None, ""]

    # how to more conviniently finish (upgrade UX)?
    print(f"✅ Press 'Enter' twice to save\n\n📆 Save up to {cal_lim} {event}\n\n✍️ Write on your canvas\n")
    fullnote = []

    while True:
        note = input()

        if(note == ""):
            break

        fullnote.append(note)

    finished_thoughts = "\n".join(fullnote) # ??
    title = autotitle(finished_thoughts)
    #print(title)
    events = parse_event(finished_thoughts)
    final_text = finished_thoughts

    if events and events["time"] not in bad_times: # if we have events, let's go
        header = "--- UPCOMING ---\n"
        header += f"- Event: {events['name']} at {events['time']}\n"
        header += "----------------\n\n"

        note_to_save = header + finished_thoughts

    saveandclose(title, finished_thoughts)


'''
for part 2, the ultimate concept is to create a simple non-visual calendar that parses strings to find the date in the user input
for example, if I have 'work tomorrow @ 3' then it should save and update a file which contains the user's calendar
UX should be seamless. if command is unclear, program should ask for a clearer input. 

recurrences if possible? would be fire
event conflict warnings and event details
+ know the months of the year 
+ know the days of the week
cannot make events in the past
keyword guide if user requires assistance
'''


def parse_event(raw_txt): # new Calendar parsing engine
    found_dates = search_dates(raw_txt, settings = {'PREFER_DATES_FROM': 'future'})
    if not found_dates:
        return {'name': raw_txt, "time": "Unspecified time"}

    date_str, parsed_dt = found_dates[0]
    clean_name = raw_txt.replace(date_str, "").replace("@", "").strip()
    return {"name": clean_name, "time": parsed_dt.strftime("%Y-%m-%d-%H:%M")}

def calendar(): # RESUME HERE INTEGRATING THE DATE LIBRARY
    width = 50

    print("=".center(width, "="))
    type_print("Calendar".center(width))
    print("=".center(width, "="))
    today = datetime.date.today()
    events = []
    '''
    type_print(f"Welcome to Calendar. Today is {today.strftime('%m/%d/%Y')}.")  # Americanize the time
    type_print(f"Calendar allows you to create your calendar simply by typing. \nYou can get started by saying... \n- Drink water next Thursday \n- Shopping @ noon \n- Shreksophone concert 01/01/2026") # eventually fill with suggestions; use "random" library to dynamically swap names? absolutely uneccessary but super cool
    print("\nEnter your event (e.g., 'Dentist on 01/15/2025'). Type 'exit' to finish.")
    '''

    repeat_keywords = ["weekly", "daily", "weekdays", "MWF", "weekends"]

    while True:
        entry = input("Event: ")
        if(entry.lower() == "exit"):
            break

        repeat = ""

        lowerentry = entry.lower()
        for word in repeat_keywords:
            if word in lowerentry:
                repeat = word
                entry = entry.replace(word, "").replace(word.upper(), "").strip()
                break

        structured_event = parse_event(entry)

        events.append({
            "name": structured_event["name"],
            "date": structured_event["date"],
            "time": structured_event["time"],
            "repeat": repeat
        })
        print(f'"{structured_event["name"]}" saved for {structured_event["time"]} {repeat}')


    savecsv(events)
    # keep this for later: type_print("Your events have been saved to your device ☁️")

def savecsv(events):
    filename = "my_smpl_cal.csv"
    headers = ["name", "date", "time", "repeat"]

    with open(filename, "w", newline = "") as file:
        writer = csv.DictWriter(file, fieldnames = headers)

        writer.writeheader()
        writer.writerows(events)


if __name__ == "__main__":
    welcome()
