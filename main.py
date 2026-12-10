from datetime import datetime, timedelta
import json
import math
from pathlib import Path
import re
from tkinter import *
from tkinter.filedialog import *
import urllib.request

import customtkinter as ctk
import sqlite3
import tkintermapview

DATABASE_PATH = Path(__file__).with_name("database.db")

DEFAULT_MARKER_CIRCLE_COLOR = "#9B261E"
DEFAULT_MARKER_OUTSIDE_COLOR = "#C5542D"
DEFAULT_MARKER_TEXT_COLOR = "#9B261E"
TOUR_PATH_COLOR = "#1A5FB4"
TOUR_PATH_WIDTH = 4

DEFAULT_LOCATION_CLOSING_TIME = "23:59"
DEFAULT_LOCATION_OPENING_TIME = "0:00"
DEFAULT_TOUR_START = "10:00"
DEFAULT_TRAVEL_DURATION = "0:30"
DEFAULT_VISIT_DURATION = "1:00"
TOUR_TIME_STEP = 15

SELECTED_MARKER_CIRCLE_COLOR = "#1A5FB4"
SELECTED_MARKER_OUTSIDE_COLOR = "#3584E4"
SELECTED_MARKER_TEXT_COLOR = "#1A5FB4"

class Navbar(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Tour Creator")
        self.geometry("1400x1000")
        ctk.set_appearance_mode("dark")

        self.navbar_expand = True

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.navbar_frame = Frame(self, bg="#3b9404", width=1200, height=200)
        self.navbar_frame.grid(row=0,column=0, sticky="we")

        self.content_frame = Frame(self, bg="#1c211d")
        self.content_frame.grid(row=1,column=0, sticky="wsne")

        self.toggle_button = Button(self.navbar_frame, text="=", bg="#065c0e", fg="#FFFFFF", cursor="hand2", font=("Arial", 16), relief="flat", command=self.toggle_navbar)
        self.toggle_button.pack(padx=10,pady=10, anchor="w", side="left")

        self.nav_buttons = []
        for text in ["Map", "Add Location", "Add Information", "Edit Location", "Edit Information"]:
            btn = Button(self.navbar_frame, text=text, bg="#1c8c25", fg="#FFFFFF", font=("Arial, 14"), relief="flat",cursor="hand2", anchor="center", command=lambda t=text: self.navigate_to(t))
            btn.pack(fill="x", pady=5, padx=10, side="left")
            self.nav_buttons.append(btn)

        self.content_label = Label(self.content_frame, text="Tour Creator", bg="#1f6b2e", font=("Arial", 24), anchor="center")
        self.content_label.pack(expand=True)

    def toggle_navbar(self):
        if self.navbar_expand:
            self.navbar_frame.config(height=50)
            self.toggle_button.config(text="x", font=("Arial", 12))
            for btn in self.nav_buttons:
                btn.pack_forget()
            self.navbar_expand = False
        else:
            self.navbar_frame.config(height=200)
            self.toggle_button.config(text="=", font=("Arial", 16), relief="flat")
            for btn in self.nav_buttons:
                btn.pack(fill="x", pady=5, padx=10, side="left")
            self.navbar_expand = True

    form_active = False
    table_active = False
    map_active = False
    def navigate_to(self, page_name, id = -1):
        if self.form_active:
            self.content_frame.form_frame.destroy()
            self.form_active = False
        if self.table_active:
            self.content_frame.table_frame.destroy()
            self.table_active = False
        if self.map_active:
            self.content_frame.map_frame.pack_forget()
            self.map_active = False
        match page_name:
            case "Add Location":
                self.content_label.pack_forget()
                self.content_frame.form_frame = Frame(self.content_frame, bg="#000000", height=600, width=600, pady=20, padx=50)
                self.content_frame.form_frame.pack()
                self.form_active = True
                self.location_inputs = ["Name", "X-Coordinate", "Y-Coordinate"]
                self.location_values = []
                for input in self.location_inputs:
                    input_frame = Frame(self.content_frame.form_frame, bg="#000000", pady=20)
                    input_frame.pack()
                    label = ctk.CTkLabel(input_frame, text="Enter Location " + input + ": ", width=200)
                    label.pack(side="left")
                    textbox = ctk.CTkEntry(input_frame)
                    textbox.pack(side="right")
                    self.location_values.append(textbox)
                input_frame = Frame(self.content_frame.form_frame, bg="#000000", pady=20)
                input_frame.pack()
                button = ctk.CTkButton(input_frame, text="Submit", command=self.add_location, fg_color="#343638")
                button.pack(side="left")
                self.location_message = ctk.CTkLabel(self.content_frame.form_frame, text="")
                self.location_message.pack(pady=(0, 10))
            case "Add Information":
                self.content_label.pack_forget()
                self.content_frame.form_frame = ctk.CTkScrollableFrame(
                    self.content_frame,
                    fg_color="#000000",
                )
                self.content_frame.form_frame.pack(
                    fill="both", expand=True, padx=20, pady=20
                )
                self.form_active = True
                self.location_inputs = ["Name", "Opening Time", "Closing Time", "Visit Duration", "Entry Price", "Country", "City", "Address", "Description"]
                self.location_values = []
                for input in self.location_inputs:
                    input_frame = Frame(self.content_frame.form_frame, bg="#000000", pady=20)
                    input_frame.pack()
                    if(input == "Name"):
                        label = ctk.CTkLabel(input_frame, text="Select Location " + input + ": ", width=200)
                        label.pack(side="left")
                        locations = self.get_all_locations_id_name()
                        select = ctk.CTkOptionMenu(input_frame, values=locations, fg_color="#343638", button_color="#232527") 
                        select.pack(side="right")
                        self.location_values.append(select)
                    elif(input == "Description"):
                        label = ctk.CTkLabel(input_frame, text="Enter Location " + input + ": ", width=200)
                        label.pack(side="left")
                        textbox = ctk.CTkTextbox(input_frame)
                        textbox.pack(side="right")
                        self.location_values.append(textbox)
                    else:
                        label = ctk.CTkLabel(input_frame, text="Enter Location " + input + ": ", width=200)
                        label.pack(side="left")
                        textbox = ctk.CTkEntry(input_frame)
                        textbox.pack(side="right")
                        self.location_values.append(textbox)
                input_frame = Frame(self.content_frame.form_frame, bg="#000000", pady=20)
                input_frame.pack()
                button = ctk.CTkButton(input_frame, text="Submit", command=self.add_description, fg_color="#343638")
                button.pack(side="left")
                self.location_message = ctk.CTkLabel(self.content_frame.form_frame, text="")
                self.location_message.pack(pady=(0, 10))
            case "Edit Location":
                self.content_label.pack_forget()
                self.content_frame.table_frame = ctk.CTkScrollableFrame(
                                    self.content_frame,
                                    fg_color="#000000",
                                )
                self.content_frame.table_frame.pack(
                                    fill="both", expand=True, padx=20, pady=20
                                )
                self.table_active = True
                locations = self.get_all_locations_full()
                headers = ["ID", "Location Name", "X-Coordinate", "Y-Coordinate", "Edit", "Delete"]
                for i in range(len(headers)):
                    label = ctk.CTkLabel(self.content_frame.table_frame, text=headers[i], font=("Arial", 16, "bold"))
                    label.grid(row=0, column=i, padx=5, pady=5)
                for i in range(len(locations)):
                    label = ctk.CTkLabel(self.content_frame.table_frame, text=locations[i]["place_id"], font=("Arial", 12))
                    label.grid(row=i+1, column=0, padx=5, pady=5)
                    label = ctk.CTkLabel(self.content_frame.table_frame, text=locations[i]["name"], font=("Arial", 12))
                    label.grid(row=i+1, column=1, padx=5, pady=5)
                    label = ctk.CTkLabel(self.content_frame.table_frame, text=locations[i]["coordinate_x"], font=("Arial", 12))
                    label.grid(row=i+1, column=2, padx=5, pady=5)
                    label = ctk.CTkLabel(self.content_frame.table_frame, text=locations[i]["coordinate_y"], font=("Arial", 12))
                    label.grid(row=i+1, column=3, padx=5, pady=5)
                    update_button = ctk.CTkButton(self.content_frame.table_frame, text="Edit",  command=lambda x="EL", y=locations[i]["place_id"]: self.navigate_to(x, y), fg_color="#198926")
                    update_button.grid(row=i+1, column=4, padx=5, pady=5)
                    delete_button = ctk.CTkButton(self.content_frame.table_frame, text="Delete",  command=lambda x=locations[i]["place_id"]: self.delete_location(x), fg_color="#C30D0D")
                    delete_button.grid(row=i+1, column=5, padx=5, pady=5)
            case "EL":
                self.content_label.pack_forget()
                self.content_frame.form_frame = Frame(self.content_frame, bg="#000000", height=600, width=600, pady=20, padx=50)
                self.content_frame.form_frame.pack()
                self.form_active = True
                locations = self.get_all_locations_full()
                location = ["NULL","NULL","NULL"]
                for i in range(len(locations)):
                    if(locations[i]["place_id"] == id):
                        location[0] = locations[i]["name"]
                        location[1] = locations[i]["coordinate_x"]
                        location[2] = locations[i]["coordinate_y"]
                self.location_inputs = ["Name", "X-Coordinate", "Y-Coordinate"]
                self.location_values = []
                for i, input in enumerate(self.location_inputs):
                    input_frame = Frame(self.content_frame.form_frame, bg="#000000", pady=20)
                    input_frame.pack()
                    label = ctk.CTkLabel(input_frame, text="Enter Location " + input + ": ", width=200)
                    label.pack(side="left")
                    textbox = ctk.CTkEntry(input_frame)
                    textbox.insert(0, location[i])
                    textbox.pack(side="right")
                    self.location_values.append(textbox)
                input_frame = Frame(self.content_frame.form_frame, bg="#000000", pady=20)
                input_frame.pack()
                button = ctk.CTkButton(input_frame, text="Update", command=lambda x=id: self.update_location(x), fg_color="#343638")
                button.pack(side="left")
                self.location_message = ctk.CTkLabel(self.content_frame.form_frame, text="")
                self.location_message.pack(pady=(0, 10))
            case "Edit Information":
                self.content_label.pack_forget()
                self.content_frame.table_frame = ctk.CTkScrollableFrame(
                                    self.content_frame,
                                    fg_color="#000000",
                                )
                self.content_frame.table_frame.pack(
                                    fill="both", expand=True, padx=20, pady=20
                                )
                self.table_active = True
                descriptions = self.get_all_description_full()
                locations = self.get_all_locations_full()
                data = []
                for i in range(len(descriptions)):
                    record = [descriptions[i]["description_id"],descriptions[i]["place_id"],"NULL",descriptions[i]["opening_time"],descriptions[i]["closing_time"],descriptions[i]["visit_duration"],descriptions[i]["entry_price"],descriptions[i]["country"],descriptions[i]["city"],descriptions[i]["address"]," ".join(descriptions[i]["description"].split()[:5])]
                    for j in range(len(locations)):
                        if(descriptions[i]["place_id"] == locations[j]["place_id"]):
                            record[2] = locations[j]["name"]
                    data.append(record)

                headers = ["ID", "Location ID", "Location Name", "Opening Time", "Closing Time", "Visit Duration", "Entry Price", "Country", "City", "Address", "Description", "Edit", "Delete"]
                for i in range(len(headers)):
                    label = ctk.CTkLabel(self.content_frame.table_frame, text=headers[i], font=("Arial", 16, "bold"))
                    label.grid(row=0, column=i, padx=5, pady=5)
                for i in range(len(data)):
                    for j in range(len(data[i])):
                        label = ctk.CTkLabel(self.content_frame.table_frame, text=data[i][j], font=("Arial", 12))
                        label.grid(row=i+1, column=j, padx=5, pady=5)
                    update_button = ctk.CTkButton(self.content_frame.table_frame, text="Edit",  command=lambda x="EI", y=data[i][0]: self.navigate_to(x, y), fg_color="#198926")
                    update_button.grid(row=i+1, column=j+1, padx=5, pady=5)
                    delete_button = ctk.CTkButton(self.content_frame.table_frame, text="Delete",  command=lambda x=data[i][0]: self.delete_description(x), fg_color="#C30D0D")
                    delete_button.grid(row=i+1, column=j+2, padx=5, pady=5)
            case "EI":
                self.content_label.pack_forget()
                self.content_frame.form_frame = Frame(self.content_frame, bg="#000000", height=600, width=600, pady=20, padx=50)
                self.content_frame.form_frame.pack()
                self.form_active = True
                descriptions = self.get_all_description_full()
                description = ["NULL","NULL","NULL","NULL","NULL","NULL","NULL","NULL","NULL"]
                for i in range(len(descriptions)):
                    if(descriptions[i]["description_id"] == id):
                        locations = self.get_all_locations_id_name()
                        for location in locations:
                            if location.split()[0].strip() == str(descriptions[i]["place_id"]):
                                description[0] = location
                        description[1] = descriptions[i]["opening_time"]
                        description[2] = descriptions[i]["closing_time"]
                        description[3] = descriptions[i]["visit_duration"]
                        description[4] = descriptions[i]["entry_price"]
                        description[5] = descriptions[i]["country"]  
                        description[6] = descriptions[i]["city"]
                        description[7] = descriptions[i]["address"]
                        description[8] = descriptions[i]["description"]                     
                self.location_message = ctk.CTkLabel(self.content_frame.form_frame, text="")
                self.location_message.pack(pady=(0, 10))
                self.form_active = True
                self.location_inputs = ["Name", "Opening Time", "Closing Time", "Visit Duration", "Entry Price", "Country", "City", "Address", "Description"]
                self.location_values = []
                for i,input in enumerate(self.location_inputs):
                    input_frame = Frame(self.content_frame.form_frame, bg="#000000", pady=20)
                    input_frame.pack()
                    if(input == "Name"):
                        label = ctk.CTkLabel(input_frame, text="Select Location " + input + ": ", width=200)
                        label.pack(side="left")
                        locations = self.get_all_locations_id_name()
                        select = ctk.CTkOptionMenu(input_frame, values=locations, fg_color="#343638", button_color="#232527") 
                        select.set(description[i])
                        select.pack(side="right")
                        self.location_values.append(select)
                    elif(input == "Description"):
                        label = ctk.CTkLabel(input_frame, text="Enter Location " + input + ": ", width=200)
                        label.pack(side="left")
                        textbox = ctk.CTkTextbox(input_frame)
                        textbox.insert("1.0", description[i])
                        textbox.pack(side="right")
                        self.location_values.append(textbox)
                    else:
                        label = ctk.CTkLabel(input_frame, text="Enter Location " + input + ": ", width=200)
                        label.pack(side="left")
                        textbox = ctk.CTkEntry(input_frame)
                        textbox.insert(0, description[i])
                        textbox.pack(side="right")
                        self.location_values.append(textbox)
                input_frame = Frame(self.content_frame.form_frame, bg="#000000", pady=20)
                input_frame.pack()
                button = ctk.CTkButton(input_frame, text="Update", command=lambda x=id: self.update_description(x), fg_color="#343638")
                button.pack(side="left")
                self.location_message = ctk.CTkLabel(self.content_frame.form_frame, text="")
                self.location_message.pack(pady=(0, 10))
            case "Map":
                self.content_label.pack_forget()
                if not hasattr(self.content_frame, "map_frame"):
                    self.content_frame.map_frame = Frame(self.content_frame, bg="#000000", height=600, width=600)
                    self.button_create_tour = ctk.CTkButton(self.content_frame.map_frame, text="Create Tour", command=self.create_tour, fg_color="#343638")
                    self.button_create_tour.pack(side="right", anchor="ne")
                self.content_frame.map_frame.pack(fill="both", expand=True, padx=20, pady=20)
                self.map_active = True
                self.import_map()

            case _:
                self.content_label.pack(expand=True)
                print("XD")

    def add_location(self):
        """Validate form fields and save a new place to the SQLite database."""
        name, x_coordinate, y_coordinate = (
            textbox.get().strip() for textbox in self.location_values
        )

        if not name:
            self.location_message.configure(
                text="Podaj nazwę lokalizacji.", text_color="#ff6b6b"
            )
            return

        try:
            x_coordinate = float(x_coordinate)
            y_coordinate = float(y_coordinate)
            if not math.isfinite(x_coordinate) or not math.isfinite(y_coordinate):
                raise ValueError
        except ValueError:
            self.location_message.configure(
                text="Współrzędne muszą być liczbami.", text_color="#ff6b6b"
            )
            return

        try:
            with sqlite3.connect(DATABASE_PATH) as connection:
                connection.execute(
                    """
                    INSERT INTO places (name, coordinate_x, coordinate_y)
                    VALUES (?, ?, ?)
                    """,
                    (name, x_coordinate, y_coordinate),
                )
        except sqlite3.Error as error:
            self.location_message.configure(
                text=f"Nie udało się zapisać lokalizacji: {error}", text_color="#ff6b6b"
            )
            return

        for textbox in self.location_values:
            textbox.delete(0, END)
        self.location_message.configure(
            text="Lokalizacja została dodana.", text_color="#61d46b"
        )

    def normalize_legacy_time(self, value):
        """Pad a valid one-digit hour from older saved records before update."""
        match = re.fullmatch(r"(\d{1,2}):([0-5]\d)", value)
        if match:
            return f"{int(match.group(1)):02d}:{match.group(2)}"
        return value

    def validate_visit_times(self, opening_time, closing_time, visit_duration):
        """Check that hours and visit duration use HH:MM and fit the opening window."""
        clock_pattern = r"(?:[01]?\d|2[0-3]):[0-5]\d"
        duration_pattern = r"(?:[01]?\d|2[0-3]):[0-5]\d"

        if not re.fullmatch(clock_pattern, opening_time):
            return "Godzinę otwarcia podaj w formacie HH:MM, np. 09:00."
        if not re.fullmatch(clock_pattern, closing_time):
            return "Godzinę zamknięcia podaj w formacie HH:MM, np. 17:00."
        if not re.fullmatch(duration_pattern, visit_duration):
            return "Czas wizyty podaj w formacie HH:MM, np. 01:30."

        def to_minutes(value):
            hours, minutes = map(int, value.split(":"))
            return hours * 60 + minutes

        opening_minutes = to_minutes(opening_time)
        closing_minutes = to_minutes(closing_time)
        duration_minutes = to_minutes(visit_duration)

        if opening_minutes >= closing_minutes:
            return "Godzina otwarcia musi być wcześniejsza niż godzina zamknięcia."
        if duration_minutes > closing_minutes - opening_minutes:
            return "Czas wizyty nie mieści się w godzinach otwarcia."
        return None

    def add_description(self):
        """Validate and save information associated with the selected place."""
        (
            place,
            opening_time,
            closing_time,
            visit_duration,
            entry_price,
            country,
            city,
            address,
        ) = (textbox.get().strip() for textbox in self.location_values[:-1])
        description = self.location_values[-1].get("1.0", "end").strip()

        time_error = self.validate_visit_times(
            opening_time, closing_time, visit_duration
        )
        if time_error:
            self.location_message.configure(text=time_error, text_color="#ff6b6b")
            return

        try:
            place_id = int(place.split(maxsplit=1)[0])
        except (IndexError, ValueError):
            self.location_message.configure(
                text="Wybierz poprawną lokalizację.", text_color="#ff6b6b"
            )
            return


        try:
            entry_price = float(entry_price)
            if not math.isfinite(entry_price) or entry_price < 0:
                raise ValueError
        except ValueError:
            self.location_message.configure(
                text="Cena wstępu musi być liczbą większą lub równą 0.",
                text_color="#ff6b6b",
            )
            return

        try:
            with sqlite3.connect(DATABASE_PATH) as connection:
                connection.execute("PRAGMA foreign_keys = ON")
                place_exists = connection.execute(
                    "SELECT 1 FROM places WHERE place_id = ?", (place_id,)
                ).fetchone()
                if place_exists is None:
                    self.location_message.configure(
                        text="Wybrana lokalizacja nie istnieje w bazie.",
                        text_color="#ff6b6b",
                    )
                    return

                connection.execute(
                    """
                    INSERT INTO descriptions (
                        place_id, opening_time, closing_time, visit_duration,
                        entry_price, country, city, address, description
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        place_id,
                        opening_time,
                        closing_time,
                        visit_duration,
                        entry_price,
                        country,
                        city,
                        address,
                        description,
                    ),
                )
        except sqlite3.Error as error:
            self.location_message.configure(
                text=f"Nie udało się zapisać informacji: {error}",
                text_color="#ff6b6b",
            )
            return

        for textbox in self.location_values[1:-1]:
            textbox.delete(0, END)
        self.location_values[-1].delete("1.0", "end")
        self.location_message.configure(
            text="Informacje zostały dodane.", text_color="#61d46b"
        )

    def get_all_locations_id_name(self):
        """Return all places as dictionaries containing their ID and name."""
        try:
            with sqlite3.connect(DATABASE_PATH) as connection:
                rows = connection.execute(
                    "SELECT place_id, name FROM places ORDER BY name"
                ).fetchall()
        except sqlite3.Error as error:
            print(f"Nie udało się odczytać lokalizacji: {error}")
            return []

        return [str(place_id)+" "+name for place_id, name in rows]

    def get_all_locations_full(self):
        """Return every place record as a dictionary."""
        try:
            with sqlite3.connect(DATABASE_PATH) as connection:
                connection.row_factory = sqlite3.Row
                rows = connection.execute(
                    """
                    SELECT place_id, name, coordinate_x, coordinate_y
                    FROM places
                    ORDER BY place_id
                    """
                ).fetchall()
        except sqlite3.Error as error:
            print(f"Nie udało się odczytać lokalizacji: {error}")
            return []

        return [dict(row) for row in rows]

    def get_all_description_full(self):
        """Return every description record as a dictionary."""
        try:
            with sqlite3.connect(DATABASE_PATH) as connection:
                connection.row_factory = sqlite3.Row
                rows = connection.execute(
                    """
                    SELECT
                        description_id, place_id, opening_time, closing_time,
                        visit_duration, entry_price, country, city, address,
                        description
                    FROM descriptions
                    ORDER BY description_id
                    """
                ).fetchall()
        except sqlite3.Error as error:
            print(f"Nie udało się odczytać opisów: {error}")
            return []

        return [dict(row) for row in rows]

    def get_place_tour_info(self, place_id):
        try:
            with sqlite3.connect(DATABASE_PATH) as connection:
                connection.row_factory = sqlite3.Row
                row = connection.execute(
                    """
                    SELECT
                        p.name,
                        p.coordinate_x,
                        p.coordinate_y,
                        d.opening_time,
                        d.closing_time,
                        d.visit_duration
                    FROM places p
                    LEFT JOIN descriptions d ON p.place_id = d.place_id
                    WHERE p.place_id = ?
                    LIMIT 1
                    """,
                    (place_id,)
                ).fetchone()
        except sqlite3.Error as error:
            print(f"Nie udało się pobrać danych miejsca: {error}")
            return None

        return dict(row) if row else None

    def delete_location(self, id):
        """Delete a place and the descriptions connected to it."""
        try:
            place_id = int(id)
        except (TypeError, ValueError):
            return False, self.navigate_to("Edit Location")

        if place_id < 1:
            return False, self.navigate_to("Edit Location")

        try:
            with sqlite3.connect(DATABASE_PATH) as connection:
                connection.execute("PRAGMA foreign_keys = ON")
                location_exists = connection.execute(
                    "SELECT 1 FROM places WHERE place_id = ?", (place_id,)
                ).fetchone()
                if location_exists is None:
                    return False, self.navigate_to("Edit Location")

                # The schema does not define ON DELETE CASCADE, so remove child
                # records first to keep the database consistent.
                connection.execute(
                    "DELETE FROM descriptions WHERE place_id = ?", (place_id,)
                )
                connection.execute(
                    "DELETE FROM places WHERE place_id = ?", (place_id,)
                )
        except sqlite3.Error as error:
            print(f"Nie udało się usunąć lokalizacji: {error}")
            return False, self.navigate_to("Edit Location")

        return True, self.navigate_to("Edit Location")

    def delete_description(self, id):
        """Delete the description identified by ``id``."""
        try:
            description_id = int(id)
        except (TypeError, ValueError):
            return False, self.navigate_to("Edit Information")

        if description_id < 1:
            return False, self.navigate_to("Edit Information")

        try:
            with sqlite3.connect(DATABASE_PATH) as connection:
                cursor = connection.execute(
                    "DELETE FROM descriptions WHERE description_id = ?",
                    (description_id,),
                )
        except sqlite3.Error as error:
            print(f"Nie udało się usunąć opisu: {error}")
            return False, self.navigate_to("Edit Information")

        return cursor.rowcount > 0, self.navigate_to("Edit Information")

    def update_location(self, id):
        """Update the supplied fields of a place and return whether it exists."""
        try:
            place_id = int(id)
        except (TypeError, ValueError):
            return False, self.navigate_to("Edit Location")
        name, coordinate_x, coordinate_y = (
                    textbox.get().strip() for textbox in self.location_values
                )

        if place_id < 1:
            return False, self.navigate_to("Edit Location")

        fields = []
        values = []

        if name is not None:
            name = str(name).strip()
            if not name:
                return False
            fields.append("name = ?")
            values.append(name)

        for column, coordinate in (
            ("coordinate_x", coordinate_x),
            ("coordinate_y", coordinate_y),
        ):
            if coordinate is None:
                continue
            try:
                coordinate = float(coordinate)
                if not math.isfinite(coordinate):
                    raise ValueError
            except (TypeError, ValueError):
                return False
            fields.append(f"{column} = ?")
            values.append(coordinate)

        if not fields:
            return False, self.navigate_to("Edit Location")

        try:
            with sqlite3.connect(DATABASE_PATH) as connection:
                cursor = connection.execute(
                    f"UPDATE places SET {", ".join(fields)} WHERE place_id = ?",
                    (*values, place_id),
                )
        except sqlite3.Error as error:
            print(f"Nie udało się zaktualizować lokalizacji: {error}")
            return False, self.navigate_to("Edit Location")

        return cursor.rowcount > 0, self.navigate_to("Edit Location")

    def update_description(self, id):
        """Update the supplied fields of a description and return whether it exists."""
        try:
            description_id = int(id)
        except (TypeError, ValueError):
            return False

        if description_id < 1:
            return False

        fields = []
        values = []

        (
            place,
            opening_time,
            closing_time,
            visit_duration,
            entry_price,
            country,
            city,
            address,
        ) = (textbox.get().strip() for textbox in self.location_values[:-1])
        description = self.location_values[-1].get("1.0", "end").strip()

        opening_time = self.normalize_legacy_time(opening_time)
        closing_time = self.normalize_legacy_time(closing_time)
        visit_duration = self.normalize_legacy_time(visit_duration)

        time_error = self.validate_visit_times(
            opening_time, closing_time, visit_duration
        )
        if time_error:
            self.location_message.configure(text=time_error, text_color="#ff6b6b")
            return

        try:
            place_id = int(place.split(maxsplit=1)[0])
        except (IndexError, ValueError):
            self.location_message.configure(
                text="Wybierz poprawną lokalizację.", text_color="#ff6b6b"
            )
            return

        if place_id is not None:
            try:
                place_id = int(place_id)
            except (TypeError, ValueError):
                return False
            if place_id < 1:
                return False
            fields.append("place_id = ?")
            values.append(place_id)

        for column, value in (
            ("opening_time", opening_time),
            ("closing_time", closing_time),
            ("visit_duration", visit_duration),
            ("country", country),
            ("city", city),
            ("address", address),
            ("description", description),
        ):
            if value is not None:
                fields.append(f"{column} = ?")
                values.append(str(value).strip())

        if entry_price is not None:
            try:
                entry_price = float(entry_price)
                if not math.isfinite(entry_price) or entry_price < 0:
                    raise ValueError
            except (TypeError, ValueError):
                return False
            fields.append("entry_price = ?")
            values.append(entry_price)

        if not fields:
            return False

        try:
            with sqlite3.connect(DATABASE_PATH) as connection:
                connection.execute("PRAGMA foreign_keys = ON")
                if place_id is not None:
                    place_exists = connection.execute(
                        "SELECT 1 FROM places WHERE place_id = ?", (place_id,)
                    ).fetchone()
                    if place_exists is None:
                        return False, self.navigate_to("Edit Information")

                cursor = connection.execute(
                    f"UPDATE descriptions SET {", ".join(fields)} "
                    "WHERE description_id = ?",
                    (*values, description_id),
                )
        except sqlite3.Error as error:
            print(f"Nie udało się zaktualizować opisu: {error}")
            return False

        return cursor.rowcount > 0, self.navigate_to("Edit Information")

    def import_map(self):
        if not hasattr(self, "map_widget"):
            self.map_widget = tkintermapview.TkinterMapView(self.content_frame.map_frame, width=600, height=600)

            # Use Google Maps tile server
            self.map_widget.set_tile_server("https://mt0.google.com/vt/lyrs=m&hl=pl&x={x}&y={y}&z={z}&s=Ga", max_zoom=22)

            # Put the view in the center of Poland
            self.map_widget.set_position(52.0, 19.0)
            self.map_widget.set_zoom(6)
            self.map_widget.pack(side="left", fill="both", expand=True)

            self.map_widget.add_right_click_menu_command(label="Add Location", command=self.add_location_from_map, pass_coords=True)

        self.sync_map_markers()

    def create_place_marker(self, place_id, name, x, y, selected=False):
        marker_circle_color = SELECTED_MARKER_CIRCLE_COLOR if selected else DEFAULT_MARKER_CIRCLE_COLOR
        marker_outside_color = SELECTED_MARKER_OUTSIDE_COLOR if selected else DEFAULT_MARKER_OUTSIDE_COLOR
        marker_text_color = SELECTED_MARKER_TEXT_COLOR if selected else DEFAULT_MARKER_TEXT_COLOR
        return self.map_widget.set_marker(x, y, text=name, data=place_id, marker_color_circle=marker_circle_color, marker_color_outside=marker_outside_color, text_color=marker_text_color, command=self.select_marker)

    def update_add_tour_button_state(self):
        button = getattr(self, "add_tour_location_button", None)
        if button is not None and button.winfo_exists():
            state = "normal" if getattr(self, "selected_place_id", None) is not None else "disabled"
            button.configure(state=state)

    def sync_map_markers(self):
        self.map_widget.delete_all_marker()

        for place in self.get_all_locations_full():
            x, y = place["coordinate_x"], place["coordinate_y"]
            if x is not None and y is not None:
                self.create_place_marker(place["place_id"], place["name"], x, y)

        self.update_add_tour_button_state()

    def select_marker(self, marker):
        if getattr(self, "selected_marker", None) is not None:
            old_marker = self.selected_marker

            x, y = old_marker.position
            place_id, name = old_marker.data, old_marker.text

            old_marker.delete()
            self.create_place_marker(place_id, name, x, y)

        x, y = marker.position
        place_id, name = marker.data, marker.text

        marker.delete()
        new_marker = self.create_place_marker(place_id, name, x, y, True)

        self.selected_marker = new_marker
        self.selected_place_id = place_id

        self.update_add_tour_button_state()

    def create_tour(self):
        self.button_create_tour.pack_forget()
        self.content_frame.map_frame.tour_creator_frame = ctk.CTkScrollableFrame(self.content_frame.map_frame, fg_color="#27571A")
        self.content_frame.map_frame.tour_creator_frame.pack(side="right", fill="y")

        self.tour_locations = []
        self.tour_path = None
        self.tour_start_time = datetime.strptime(DEFAULT_TOUR_START, "%H:%M")
        self.tour_travel_cache = {}
        self.tour_widgets = []

        # Row 1: tour start time + tour time adjustment buttons
        tour_start_row = ctk.CTkFrame(self.content_frame.map_frame.tour_creator_frame, fg_color="transparent")
        tour_start_row.pack(fill="x", pady=(0, 5))

        self.subtract_tour_time_button = ctk.CTkButton(tour_start_row, text="-", width=30, command=self.subtract_tour_location_time, fg_color="#343638")
        self.subtract_tour_time_button.pack(side="left")

        self.tour_start_label = ctk.CTkLabel(tour_start_row, text=f"Tour Start: {self.format_time(self.tour_start_time)}", font=("Arial", 12, "bold"), justify="center")
        self.tour_start_label.pack(side="left", expand=True)

        self.add_tour_time_button = ctk.CTkButton(tour_start_row, text="+", width=30, command=self.add_tour_location_time, fg_color="#343638")
        self.add_tour_time_button.pack(side="right")

        # Row 2: add tour location button
        add_tour_location_button_state = "normal" if getattr(self, "selected_place_id", None) is not None else "disabled"
        self.add_tour_location_button = ctk.CTkButton(self.content_frame.map_frame.tour_creator_frame, text="Add Location", command=self.add_tour_location, fg_color="#343638", state=add_tour_location_button_state)
        self.add_tour_location_button.pack(fill="x", pady=(0, 5))

        # Row 3: cancel tour button + export tour button
        tour_action_row = ctk.CTkFrame(self.content_frame.map_frame.tour_creator_frame, fg_color="transparent")
        tour_action_row.pack(fill="x", pady=(0, 5))
        tour_action_row.grid_columnconfigure((0, 1), weight=1)

        self.cancel_tour_button = ctk.CTkButton(tour_action_row, text="Cancel Tour", command=self.cancel_tour, fg_color="#343638")
        self.cancel_tour_button.grid(row=0, column=0, sticky="ew", padx=(0, 2.5))

        self.export_tour_button = ctk.CTkButton(tour_action_row, text="Export Tour", command=self.export_tour, fg_color="#343638")
        self.export_tour_button.grid(row=0, column=1, sticky="ew", padx=(2.5, 0))

    def add_tour_location(self):
        place_id = getattr(self, "selected_place_id", None)
        if place_id is None:
            return

        info = self.get_place_tour_info(self.selected_place_id)
        if info is None:
            return

        self.tour_locations.append({
            "place_id": place_id,
            "name": info["name"],
            "x": info["coordinate_x"],
            "y": info["coordinate_y"],
            "opening_time": info["opening_time"] or DEFAULT_LOCATION_OPENING_TIME,
            "closing_time": info["closing_time"] or DEFAULT_LOCATION_CLOSING_TIME,
            "visit_duration": info["visit_duration"] or DEFAULT_VISIT_DURATION
        })

        self.render_tour()

    def remove_tour_location(self, index):
        if 0 <= index < len(self.tour_locations):
            self.tour_locations.pop(index)
            self.render_tour()

    def add_tour_travel(self, current_time, available_width, origin_tour_stop=None, destination_tour_stop=None):
        tour_leg = self.fetch_tour_leg(origin_tour_stop, destination_tour_stop)
        travel_end = current_time + tour_leg["duration"]

        tour_card = self.create_tour_card()
        ctk.CTkLabel(tour_card, text=f"Travel Time: {self.format_time(current_time)} - {self.format_time(travel_end)}", font=("Arial", 12), justify="center", wraplength=available_width).grid(row=0, column=0, padx=5, pady=5)

        self.tour_widgets.append(tour_card)
        return travel_end

    def fetch_tour_leg(self, origin_tour_stop, destination_tour_stop):
        if origin_tour_stop is None or destination_tour_stop is None:
            return self.parse_duration(DEFAULT_TRAVEL_DURATION)

        x1, y1 = origin_tour_stop["x"], origin_tour_stop["y"]
        x2, y2 = destination_tour_stop["x"], destination_tour_stop["y"]

        if None in (x1, y1, x2, y2):
            return {
                "duration": self.parse_duration(DEFAULT_TRAVEL_DURATION),
                "path": []
            }

        cache_key = (origin_tour_stop["place_id"], destination_tour_stop["place_id"], "driving")
        if cache_key in self.tour_travel_cache:
            return self.tour_travel_cache[cache_key]

        fallback_leg = {
            "duration": self.parse_duration(DEFAULT_TRAVEL_DURATION),
            "path": [(x1, y1), (x2, y2)]
        }

        url = f"https://router.project-osrm.org/route/v1/driving/{y1},{x1};{y2},{x2}?overview=full&geometries=geojson"
        try:
            with urllib.request.urlopen(url, timeout=5) as response:
                data = json.loads(response.read().decode())

            if data.get("code") == "Ok" and data.get("routes"):
                route = data["routes"][0]
                seconds = route["duration"]
                road_points = [(x, y) for y, x in route["geometry"]["coordinates"]]

                leg = {
                    "duration": timedelta(minutes=round(seconds / 60)),
                    "path": road_points or fallback_leg["path"],
                }

                self.tour_travel_cache[cache_key] = leg
                return leg
        except Exception as error:
            print(f"Nie udało się obliczyć trasy: {error}")

        return fallback_leg

    def render_tour(self):
        for widget in self.tour_widgets:
            widget.destroy()
        self.tour_widgets.clear()

        self.content_frame.map_frame.tour_creator_frame.update_idletasks()
        available_width = max(self.content_frame.map_frame.tour_creator_frame._parent_canvas.winfo_width() - 30, 1)

        current_time = self.tour_start_time
        total_tour_locations = len(self.tour_locations)

        for index, tour_location in enumerate(self.tour_locations):
            if index > 0:
                current_time = self.add_tour_travel(current_time, available_width, origin_tour_stop=self.tour_locations[index - 1], destination_tour_stop=tour_location)

            visit_start = current_time
            visit_end = visit_start + self.parse_duration(tour_location["visit_duration"])
            current_time = visit_end

            tour_card = self.create_tour_card()
            self.tour_widgets.append(tour_card)

            # Row 1: tour location name
            ctk.CTkLabel(tour_card, text=f"{index + 1}. {tour_location["name"]}", font=("Arial", 12, "bold"), justify="center", wraplength=available_width).grid(row=0, column=0, padx=5, pady=2.5)

            # Row 2: working hours
            ctk.CTkLabel(tour_card, text=f"Working Hours: {tour_location["opening_time"]} - {tour_location["closing_time"]}", font=("Arial", 12), justify="center", wraplength=available_width).grid(row=1, column=0, padx=5, pady=2.5)

            # Row 3: visit duration
            current_duration = self.parse_duration(tour_location["visit_duration"])
            min_duration = timedelta(minutes=TOUR_TIME_STEP)

            visit_duration_row = Frame(tour_card, bg="#000000")
            visit_duration_row.grid(row=2, column=0, sticky="ew", padx=5, pady=2.5)

            ctk.CTkButton(visit_duration_row, text="-", width=30, command=lambda idx=index: self.adjust_visit_duration(idx, -TOUR_TIME_STEP), fg_color="#343638", state="normal" if current_duration > min_duration else "disabled").pack(side="left")
            ctk.CTkLabel(visit_duration_row, text=f"Visit Duration: {tour_location["visit_duration"]}", font=("Arial", 12), justify="center").pack(side="left", expand=True, fill="x")
            ctk.CTkButton(visit_duration_row, text="+", width=30, command=lambda idx=index: self.adjust_visit_duration(idx, TOUR_TIME_STEP), fg_color="#343638").pack(side="right")

            if self.is_visit_within_hours(visit_start, visit_end, tour_location["opening_time"], tour_location["closing_time"]):
                status_text = f"Visit Time: {self.format_time(visit_start)} - {self.format_time(visit_end)}"
                status_color = None
            else:
                status_text = "Visit is not possible."
                status_color = "#FF0000"

            ctk.CTkLabel(tour_card, text=status_text, font=("Arial", 12), justify="center", wraplength=available_width, text_color=status_color).grid(row=3, column=0, padx=5, pady=5)

            tour_location_action_row = Frame(tour_card, bg="#000000")
            tour_location_action_row.grid(row=4, column=0, padx=5, pady=(0, 5))

            ctk.CTkButton(tour_location_action_row, text="↑", width=30, command=lambda idx=index: self.move_tour_location_up(idx), fg_color="#343638", state="normal" if index > 0 else "disabled").pack(side="left", padx=(0, 5))
            ctk.CTkButton(tour_location_action_row, text="↓", width=30, command=lambda idx=index: self.move_tour_location_down(idx), fg_color="#343638", state="normal" if index < total_tour_locations - 1 else "disabled").pack(side="left", padx=(0, 5))
            ctk.CTkButton(tour_location_action_row, text="Remove Location", command=lambda idx=index: self.remove_tour_location(idx), fg_color="#343638").pack(side="left")

        self.sync_tour_path()

    def sync_tour_path(self):
        if getattr(self, "tour_path", None) is not None:
            self.tour_path.delete()
            self.tour_path = None

        if not hasattr(self, "map_widget"):
            return

        tour_locations = getattr(self, "tour_locations", [])
        if len(tour_locations) < 2:
            return

        path_positions = []
        for index in range(1, len(tour_locations)):
            leg = self.fetch_tour_leg(tour_locations[index - 1], tour_locations[index])
            segment = leg["path"]

            if path_positions and segment and path_positions[-1] == segment[0]:
                path_positions.extend(segment[1:])
            else:
                path_positions.extend(segment)

        if len(path_positions) >= 2:
            self.tour_path = self.map_widget.set_path(path_positions, color=TOUR_PATH_COLOR, width=TOUR_PATH_WIDTH)

    def adjust_tour_start_time(self, minutes):
        new_time = self.tour_start_time + timedelta(minutes=minutes)

        if new_time.day != self.tour_start_time.day:
            return

        self.tour_start_time = new_time
        self.tour_start_label.configure(text=f"Tour Start: {self.format_time(self.tour_start_time)}")
        self.render_tour()

    def adjust_visit_duration(self, index, minutes):
        if not (0 <= index < len(self.tour_locations)):
            return

        current_duration = self.parse_duration(self.tour_locations[index]["visit_duration"])
        new_duration = current_duration + timedelta(minutes=minutes)

        min_duration = timedelta(minutes=TOUR_TIME_STEP)
        if new_duration < min_duration:
            return

        total_minutes = int(new_duration.total_seconds() // 60)
        hours, mins = divmod(total_minutes, 60)
        self.tour_locations[index]["visit_duration"] = f"{hours}:{mins:02d}"
        self.render_tour()

    def create_tour_card(self):
        tour_card = Frame(self.content_frame.map_frame.tour_creator_frame, bg="#000000")
        tour_card.grid_columnconfigure(0, weight=1)
        tour_card.pack(fill="x", pady=(0, 5))
        return tour_card

    def format_time(self, dt):
        return f"{dt.hour}:{dt.minute:02d}"

    def is_visit_within_hours(self, visit_start, visit_end, opening_hours, closing_hours):
        opening_dt = datetime.strptime(opening_hours, "%H:%M")
        closing_dt = datetime.strptime(closing_hours, "%H:%M")
        return opening_dt <= visit_start and visit_end <= closing_dt

    def parse_duration(self, duration):
        hours, minutes = map(int, duration.split(":"))
        return timedelta(hours=hours, minutes=minutes)

    def add_tour_location_time(self):
        self.adjust_tour_start_time(TOUR_TIME_STEP)

    def cancel_tour(self):
        if hasattr(self.content_frame.map_frame, "tour_creator_frame"):
            self.content_frame.map_frame.tour_creator_frame.destroy()
            delattr(self.content_frame.map_frame, "tour_creator_frame")

        self.tour_locations = []
        self.tour_widgets = []
        self.sync_tour_path()

        self.button_create_tour.pack(side="right", anchor="ne")

    def export_tour(self):
        if not getattr(self, "tour_locations", None):
            return

        file_path = asksaveasfilename(title="Export Tour", defaultextension=".txt", filetypes=[("Text files", "*.txt"), ("All files", "*.*")], initialfile="tour.txt")
        if not file_path:
            return

        current_time = self.tour_start_time
        lines = [f"Tour Start: {self.format_time(current_time)}", ""]

        for index, stop in enumerate(self.tour_locations):
            if index > 0:
                tour_leg = self.fetch_tour_leg(self.tour_locations[index - 1], stop)
                travel_end = current_time + tour_leg["duration"]
                lines.extend(["", f"Travel: {self.format_time(current_time)} - {self.format_time(travel_end)}", ""])
                current_time = travel_end

            visit_start = current_time
            visit_end = visit_start + self.parse_duration(stop["visit_duration"])
            current_time = visit_end

            within_hours = self.is_visit_within_hours(visit_start, visit_end, stop["opening_time"], stop["closing_time"])
            status = (f"Visit Time: {self.format_time(visit_start)} - {self.format_time(visit_end)}" if within_hours else "Visit is not possible.")
            lines.extend([f"{index + 1}. {stop['name']}", f"Working Hours: {stop["opening_time"]} - {stop["closing_time"]}", f"Visit Duration: {stop["visit_duration"]}", status])

        Path(file_path).write_text("\n".join(lines) + "\n", encoding="utf-8")

    def move_tour_location_down(self, index):
        if 0 <= index < len(self.tour_locations) - 1:
            self.tour_locations[index + 1], self.tour_locations[index] = (self.tour_locations[index], self.tour_locations[index + 1])
            self.render_tour()

    def move_tour_location_up(self, index):
        if 0 < index < len(self.tour_locations):
            self.tour_locations[index - 1], self.tour_locations[index] = (self.tour_locations[index], self.tour_locations[index - 1])
            self.render_tour()

    def subtract_tour_location_time(self):
        self.adjust_tour_start_time(-TOUR_TIME_STEP)

    def reverse_geocode_location(self, x, y):
        url = f"https://nominatim.openstreetmap.org/reverse?lat={x}&lon={y}&format=jsonv2&addressdetails=1&extratags=1&accept-language=pl"
        request = urllib.request.Request(url, headers={"User-Agent": "TourCreatorApp/1.0"})

        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                data = json.loads(response.read().decode())
        except Exception as error:
            print(f"Nie udało się pobrać danych lokalizacji: {error}")
            return None

        address_data = data.get("address") or {}
        street = address_data.get("road") or ""
        house_number = address_data.get("house_number") or ""
        street_address = f"{street} {house_number}".strip()
        city = address_data.get("city") or address_data.get("town") or address_data.get("village") or address_data.get("municipality") or ""
        country = address_data.get("country") or ""
        name = data.get("name") or street_address or city or f"Location ({x:.4f}, {y:.4f})"

        extra_tags = data.get("extratags") or {}
        description = extra_tags.get("description") or ""
        opening_time, closing_time = DEFAULT_LOCATION_OPENING_TIME, DEFAULT_LOCATION_CLOSING_TIME
        raw_opening_hours = extra_tags.get("opening_hours") or ""
        opening_hours = re.search(r"(\d{1,2}:\d{2})\s*-\s*(\d{1,2}:\d{2})", raw_opening_hours)
        if opening_hours:
            opening_time, closing_time = opening_hours.group(1), opening_hours.group(2)

        return {
            "address": street_address,
            "city": city,
            "closing_time": closing_time,
            "country": country,
            "description": description,
            "entry_price": 0.0,
            "name": name,
            "opening_time": opening_time,
            "visit_duration": DEFAULT_VISIT_DURATION,
        }

    def add_location_from_map(self, coordinates):
        x, y = coordinates
        details = self.reverse_geocode_location(x, y) or {
            "address": "",
            "city": "",
            "closing_time": DEFAULT_LOCATION_CLOSING_TIME,
            "country": "",
            "description": "",
            "entry_price": 0.0,
            "name": f"Location ({x:.4f}, {y:.4f})",
            "opening_time": DEFAULT_LOCATION_OPENING_TIME,
            "visit_duration": DEFAULT_VISIT_DURATION,
        }

        try:
            with sqlite3.connect(DATABASE_PATH) as connection:
                connection.execute("PRAGMA foreign_keys = ON")
                cursor = connection.execute(
                    """
                    INSERT INTO places (name, coordinate_x, coordinate_y)
                    VALUES (?, ?, ?)
                    """,
                    (details["name"], round(x, 6), round(y, 6)),
                )
                place_id = cursor.lastrowid

                connection.execute(
                    """
                    INSERT INTO descriptions (
                        place_id,
                        address,
                        city,
                        closing_time,
                        country,
                        description,
                        entry_price,
                        opening_time,
                        visit_duration
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        place_id,
                        details["address"],
                        details["city"],
                        details["closing_time"],
                        details["country"],
                        details["description"],
                        details["entry_price"],
                        details["opening_time"],
                        details["visit_duration"]
                    ),
                )
        except sqlite3.Error as error:
            print(f"Nie udało się zapisać lokalizacji z mapy: {error}")
            return

        self.sync_map_markers()

if __name__ == "__main__":
    app = Navbar()
    app.mainloop()
