import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime


# ==================== DATABASE SETUP ====================
class CinemaDB:
    def __init__(self, db_name="cinema.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()
        self.insert_sample_data()

    def create_tables(self):
        """Create Movie and Booking tables with proper relationships."""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS Movie (
                movie_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                genre TEXT NOT NULL,
                duration INTEGER CHECK(duration > 0),
                rating REAL CHECK(rating >= 0 AND rating <= 10),
                language TEXT NOT NULL,
                price REAL NOT NULL CHECK(price > 0),
                show_time TEXT NOT NULL,
                description TEXT
            );
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS Booking (
                booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
                movie_id INTEGER NOT NULL,
                customer_name TEXT NOT NULL,
                seats TEXT NOT NULL,
                num_seats INTEGER NOT NULL CHECK(num_seats > 0),
                booking_date TEXT NOT NULL,
                total_amount REAL NOT NULL,
                FOREIGN KEY (movie_id) REFERENCES Movie(movie_id) ON DELETE CASCADE
            );
        """)
        self.conn.commit()

    def insert_sample_data(self):
        """Insert sample movies if table is empty."""
        self.cursor.execute("SELECT COUNT(*) FROM Movie;")
        if self.cursor.fetchone()[0] > 0:
            return

        # Only Tamil movies
        movies = [
            ("Leo", "Action/Thriller", 164, 7.9, "Tamil", 290, "7:30 PM",
             "A café owner in Kashmir gets caught in a dangerous web of lies."),
            ("Vikram", "Action/Thriller", 173, 8.4, "Tamil", 300, "6:00 PM",
             "A special investigator tackles a masked murderer group."),
            ("Jailer", "Action/Drama", 168, 7.7, "Tamil", 280, "8:15 PM",
             "A retired jailer sets out on a manhunt to find his son's killers."),
            ("Master", "Action/Drama", 179, 7.8, "Tamil", 310, "7:00 PM",
             "An alcoholic professor is sent to a juvenile school."),
            ("Ponniyin Selvan", "Historical/Drama", 167, 8.0, "Tamil", 320, "5:30 PM",
             "The story of Arulmozhi Varman and the Chola dynasty."),
            ("Kantara", "Action/Drama", 150, 8.3, "Tamil", 270, "6:45 PM",
             "A small community's conflict with forest officers."),
            ("Varisu", "Action/Drama", 169, 6.9, "Tamil", 290, "8:00 PM",
             "A businessman must choose a successor among his sons."),
            ("Viduthalai", "Crime/Drama", 145, 8.1, "Tamil", 250, "7:15 PM",
             "A police constable is caught between duty and humanity."),
        ]

        self.cursor.executemany("""
            INSERT INTO Movie (title, genre, duration, rating, language, price, show_time, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """, movies)

        # Sample bookings
        bookings = [
            (1, "Rahul Sharma", "A1,A2,A3", 3, "2026-07-28", 870),
            (2, "Priya Verma", "B5,B6", 2, "2026-07-28", 600),
            (3, "Amit Kumar", "C1,C2,C3,C4", 4, "2026-07-29", 1120),
            (1, "Sneha Patel", "D7,D8", 2, "2026-07-29", 580),
            (4, "Vikram Rao", "A5", 1, "2026-07-30", 310),
            (5, "Neha Gupta", "B1,B2,B3", 3, "2026-07-30", 960),
            (6, "Arjun Mehta", "E4,E5,E6,E7", 4, "2026-07-30", 1080),
            (7, "Kiran Reddy", "C8,C9", 2, "2026-07-30", 580),
        ]

        self.cursor.executemany("""
            INSERT INTO Booking (movie_id, customer_name, seats, num_seats, booking_date, total_amount)
            VALUES (?, ?, ?, ?, ?, ?);
        """, bookings)
        self.conn.commit()

    def get_tamil_movies(self):
        """Fetch only Tamil movies."""
        self.cursor.execute(
            "SELECT * FROM Movie WHERE language = 'Tamil' ORDER BY movie_id;"
        )
        return self.cursor.fetchall()

    def get_movie_by_id(self, movie_id):
        self.cursor.execute("SELECT * FROM Movie WHERE movie_id = ?;", (movie_id,))
        return self.cursor.fetchone()

    def get_booked_seats(self, movie_id):
        """Get all already booked seats for a specific movie."""
        self.cursor.execute(
            "SELECT seats FROM Booking WHERE movie_id = ?;", (movie_id,)
        )
        rows = self.cursor.fetchall()
        booked = set()
        for row in rows:
            for seat in row[0].split(","):
                booked.add(seat.strip())
        return booked

    def add_booking(self, movie_id, customer_name, seats, num_seats, total_amount):
        booking_date = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.cursor.execute("""
            INSERT INTO Booking (movie_id, customer_name, seats, num_seats, booking_date, total_amount)
            VALUES (?, ?, ?, ?, ?, ?);
        """, (movie_id, customer_name, seats, num_seats, booking_date, total_amount))
        self.conn.commit()
        return self.cursor.lastrowid

    def get_all_bookings_with_movies(self):
        """SQL JOIN to get booking details with movie names."""
        self.cursor.execute("""
            SELECT 
                b.booking_id,
                m.title AS movie_name,
                m.language,
                m.show_time,
                b.customer_name,
                b.seats,
                b.num_seats,
                b.total_amount,
                b.booking_date
            FROM Booking b
            INNER JOIN Movie m ON b.movie_id = m.movie_id
            ORDER BY b.booking_date DESC;
        """)
        return self.cursor.fetchall()

    def close(self):
        self.conn.close()


# ==================== BOOKMYSHOW STYLE GUI ====================
class BookMyShowApp:
    BG_DARK = "#1a1a2e"
    BG_CARD = "#16213e"
    ACCENT = "#e94560"
    ACCENT_HOVER = "#ff6b81"
    TEXT_WHITE = "#ffffff"
    TEXT_GRAY = "#a0a0a0"
    TEXT_GOLD = "#ffd700"
    SUCCESS = "#2ecc71"
    SEAT_AVAILABLE = "#4a4a6a"
    SEAT_SELECTED = "#e94560"
    SEAT_BOOKED = "#555555"

    def __init__(self, root):
        self.root = root
        self.root.title("BookMyShow - Cinema Ticket Booking")
        self.root.geometry("1200x800")
        self.root.configure(bg=self.BG_DARK)
        self.root.state("zoomed")

        self.db = CinemaDB()
        self.selected_movie = None
        self.selected_seats = []
        self.current_frame = None

        self.setup_styles()
        self.show_home_screen()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=self.BG_DARK)
        style.configure("Card.TFrame", background=self.BG_CARD)
        style.configure("TLabel", background=self.BG_DARK, foreground=self.TEXT_WHITE)
        style.configure("Gold.TLabel", background=self.BG_DARK, foreground=self.TEXT_GOLD)
        style.configure("Accent.TButton",
                       background=self.ACCENT,
                       foreground=self.TEXT_WHITE,
                       font=("Helvetica", 11, "bold"),
                       padding=10)
        style.map("Accent.TButton", background=[("active", self.ACCENT_HOVER)])

    def clear_screen(self):
        if self.current_frame:
            self.current_frame.destroy()

    def show_home_screen(self):
        self.clear_screen()
        self.selected_movie = None
        self.selected_seats = []

        self.current_frame = tk.Frame(self.root, bg=self.BG_DARK)
        self.current_frame.pack(fill=tk.BOTH, expand=True)

        # Header
        header = tk.Frame(self.current_frame, bg=self.BG_DARK, height=80)
        header.pack(fill=tk.X, padx=20, pady=10)

        logo = tk.Label(header, text="🎬 Bookmovie",
                       font=("Helvetica", 28, "bold"),
                       bg=self.BG_DARK, fg=self.ACCENT)
        logo.pack(side=tk.LEFT)

        nav_frame = tk.Frame(header, bg=self.BG_DARK)
        nav_frame.pack(side=tk.RIGHT)

        tk.Button(nav_frame, text="🏠 Home", command=self.show_home_screen,
                 bg=self.BG_CARD, fg=self.TEXT_WHITE, font=("Helvetica", 11),
                 padx=15, pady=8, bd=0, cursor="hand2").pack(side=tk.LEFT, padx=5)

        tk.Button(nav_frame, text="📋 My Bookings", command=self.show_bookings,
                 bg=self.BG_CARD, fg=self.TEXT_WHITE, font=("Helvetica", 11),
                 padx=15, pady=8, bd=0, cursor="hand2").pack(side=tk.LEFT, padx=5)

        # Sub-header
        sub = tk.Label(self.current_frame, text="Now Showing - Tamil Movies",
                      font=("Helvetica", 20, "bold"),
                      bg=self.BG_DARK, fg=self.TEXT_WHITE)
        sub.pack(anchor="w", padx=30, pady=(10, 5))

        # Movies Grid
        canvas_frame = tk.Frame(self.current_frame, bg=self.BG_DARK)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        canvas = tk.Canvas(canvas_frame, bg=self.BG_DARK, highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.BG_DARK)

        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", on_mousewheel)

        movies = self.db.get_tamil_movies()
        for i, movie in enumerate(movies):
            self.create_movie_card(scroll_frame, movie, i)

    def create_movie_card(self, parent, movie, index):
        movie_id, title, genre, duration, rating, language, price, show_time, desc = movie

        card = tk.Frame(parent, bg=self.BG_CARD, bd=0, relief=tk.RAISED)
        card.grid(row=index // 4, column=index % 4, padx=15, pady=15, sticky="n")

        colors = ["#e94560", "#0f3460", "#533483", "#f39422",
                  "#16c79a", "#ef476f", "#118ab2", "#073b4c"]
        poster_color = colors[index % len(colors)]

        poster = tk.Frame(card, bg=poster_color, width=220, height=280)
        poster.pack(pady=0)
        poster.pack_propagate(False)

        tk.Label(poster, text=title[:20] + ("..." if len(title) > 20 else ""),
                font=("Helvetica", 14, "bold"), bg=poster_color, fg="white",
                wraplength=200).pack(expand=True)

        info = tk.Frame(card, bg=self.BG_CARD, padx=10, pady=10)
        info.pack(fill=tk.X)

        rating_frame = tk.Frame(info, bg="#333333", padx=8, pady=3)
        rating_frame.pack(anchor="w", pady=(0, 5))
        tk.Label(rating_frame, text=f"⭐ {rating}/10",
                bg="#333333", fg=self.TEXT_GOLD, font=("Helvetica", 10, "bold")).pack()

        tk.Label(info, text=f"{genre} • {language}",
                bg=self.BG_CARD, fg=self.TEXT_GRAY, font=("Helvetica", 10)).pack(anchor="w")

        tk.Label(info, text=f"⏱ {duration} min | 🕐 {show_time}",
                bg=self.BG_CARD, fg=self.TEXT_GRAY, font=("Helvetica", 9)).pack(anchor="w", pady=(2, 0))

        tk.Label(info, text=f"₹{int(price)}",
                bg=self.BG_CARD, fg=self.ACCENT, font=("Helvetica", 16, "bold")).pack(anchor="w", pady=(5, 0))

        book_btn = tk.Button(card, text="Book Tickets",
                            command=lambda m=movie: self.show_seat_selection(m),
                            bg=self.ACCENT, fg="white", font=("Helvetica", 12, "bold"),
                            padx=20, pady=8, bd=0, cursor="hand2",
                            activebackground=self.ACCENT_HOVER, activeforeground="white")
        book_btn.pack(pady=(10, 15), fill=tk.X, padx=10)

        def on_enter(e, c=card): c.configure(bg="#1f2b47")
        def on_leave(e, c=card): c.configure(bg=self.BG_CARD)
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)

    def show_seat_selection(self, movie):
        self.selected_movie = movie
        self.selected_seats = []
        self.clear_screen()

        self.current_frame = tk.Frame(self.root, bg=self.BG_DARK)
        self.current_frame.pack(fill=tk.BOTH, expand=True)

        # Header
        header = tk.Frame(self.current_frame, bg=self.BG_DARK, height=60)
        header.pack(fill=tk.X, padx=20, pady=10)

        tk.Button(header, text="← Back", command=self.show_home_screen,
                 bg=self.BG_CARD, fg=self.TEXT_WHITE, font=("Helvetica", 11),
                 padx=15, pady=5, bd=0, cursor="hand2").pack(side=tk.LEFT)

        title = tk.Label(header, text=f"🎬 {movie[1]} - Select Seats",
                        font=("Helvetica", 20, "bold"),
                        bg=self.BG_DARK, fg=self.TEXT_WHITE)
        title.pack(side=tk.LEFT, padx=20)

        # Movie info bar
        info_bar = tk.Frame(self.current_frame, bg=self.BG_CARD, padx=20, pady=10)
        info_bar.pack(fill=tk.X, padx=20, pady=5)

        tk.Label(info_bar, text=f"🕐 {movie[7]}  |  ⏱ {movie[3]} min  |  🎭 {movie[2]}  |  🗣 {movie[5]}",
                bg=self.BG_CARD, fg=self.TEXT_GRAY, font=("Helvetica", 11)).pack(side=tk.LEFT)

        tk.Label(info_bar, text=f"₹{int(movie[6])} per seat",
                bg=self.BG_CARD, fg=self.ACCENT, font=("Helvetica", 12, "bold")).pack(side=tk.RIGHT)

        # Screen
        screen_frame = tk.Frame(self.current_frame, bg=self.BG_DARK)
        screen_frame.pack(pady=20)

        screen = tk.Canvas(screen_frame, width=600, height=40, bg=self.BG_DARK, highlightthickness=0)
        screen.pack()
        screen.create_polygon(50, 40, 550, 40, 520, 0, 80, 0, fill="#666", outline="#888")
        screen.create_text(300, 20, text="SCREEN", fill="white", font=("Helvetica", 10, "bold"))

        # Seat Grid
        seat_container = tk.Frame(self.current_frame, bg=self.BG_DARK)
        seat_container.pack(pady=10)

        rows = ["A", "B", "C", "D", "E", "F", "G", "H"]
        cols = 10

        self.seat_buttons = {}

        # Fetch already booked seats for this movie
        booked_seats = self.db.get_booked_seats(movie[0])

        for r_idx, row in enumerate(rows):
            row_frame = tk.Frame(seat_container, bg=self.BG_DARK)
            row_frame.pack(pady=3)

            tk.Label(row_frame, text=row, bg=self.BG_DARK, fg=self.TEXT_GRAY,
                    font=("Helvetica", 10, "bold"), width=3).pack(side=tk.LEFT, padx=5)

            for c in range(1, cols + 1):
                seat_id = f"{row}{c}"
                btn = tk.Button(row_frame, text=c, width=3, height=1,
                               bg=self.SEAT_AVAILABLE, fg="white",
                               font=("Helvetica", 9), bd=0, cursor="hand2",
                               command=lambda s=seat_id: self.toggle_seat(s))
                btn.pack(side=tk.LEFT, padx=3)
                self.seat_buttons[seat_id] = btn

                # If seat is already booked, disable and grey it out
                if seat_id in booked_seats:
                    btn.config(bg=self.SEAT_BOOKED, state=tk.DISABLED, cursor="no")

        # Legend
        legend = tk.Frame(self.current_frame, bg=self.BG_DARK)
        legend.pack(pady=15)

        for color, text in [(self.SEAT_AVAILABLE, "Available"),
                           (self.SEAT_SELECTED, "Selected"),
                           (self.SEAT_BOOKED, "Booked")]:
            item = tk.Frame(legend, bg=self.BG_DARK)
            item.pack(side=tk.LEFT, padx=20)
            tk.Canvas(item, width=20, height=20, bg=color, highlightthickness=0).pack(side=tk.LEFT)
            tk.Label(item, text=text, bg=self.BG_DARK, fg=self.TEXT_GRAY,
                    font=("Helvetica", 10)).pack(side=tk.LEFT, padx=5)

        # Bottom panel
        bottom = tk.Frame(self.current_frame, bg=self.BG_CARD, padx=20, pady=15)
        bottom.pack(fill=tk.X, side=tk.BOTTOM)

        self.seat_label = tk.Label(bottom, text="No seats selected",
                                  bg=self.BG_CARD, fg=self.TEXT_WHITE,
                                  font=("Helvetica", 12))
        self.seat_label.pack(side=tk.LEFT)

        self.price_label = tk.Label(bottom, text="₹0",
                                   bg=self.BG_CARD, fg=self.ACCENT,
                                   font=("Helvetica", 20, "bold"))
        self.price_label.pack(side=tk.LEFT, padx=30)

        self.proceed_btn = tk.Button(bottom, text="Proceed to Book",
                                    command=self.show_booking_form,
                                    bg=self.ACCENT, fg="white",
                                    font=("Helvetica", 12, "bold"),
                                    padx=25, pady=10, bd=0, cursor="hand2",
                                    state=tk.DISABLED)
        self.proceed_btn.pack(side=tk.RIGHT)

    def toggle_seat(self, seat_id):
        btn = self.seat_buttons[seat_id]
        # Skip if seat is disabled (booked)
        if btn.cget("state") == tk.DISABLED:
            return

        if seat_id in self.selected_seats:
            self.selected_seats.remove(seat_id)
            btn.config(bg=self.SEAT_AVAILABLE)
        else:
            self.selected_seats.append(seat_id)
            btn.config(bg=self.SEAT_SELECTED)

        self.selected_seats.sort()
        count = len(self.selected_seats)
        total = count * self.selected_movie[6] if self.selected_movie else 0

        if count == 0:
            self.seat_label.config(text="No seats selected")
            self.price_label.config(text="₹0")
            self.proceed_btn.config(state=tk.DISABLED)
        else:
            self.seat_label.config(text=f"{count} Seat(s): {', '.join(self.selected_seats)}")
            self.price_label.config(text=f"₹{int(total)}")
            self.proceed_btn.config(state=tk.NORMAL)

    def show_booking_form(self):
        form_win = tk.Toplevel(self.root)
        form_win.title("Complete Booking")
        form_win.geometry("400x300")
        form_win.configure(bg=self.BG_DARK)
        form_win.transient(self.root)
        form_win.grab_set()

        tk.Label(form_win, text="Enter Your Details",
                font=("Helvetica", 16, "bold"),
                bg=self.BG_DARK, fg=self.TEXT_WHITE).pack(pady=15)

        tk.Label(form_win, text="Name:", bg=self.BG_DARK, fg=self.TEXT_GRAY,
                font=("Helvetica", 11)).pack(anchor="w", padx=30, pady=(10, 0))
        name_entry = tk.Entry(form_win, font=("Helvetica", 12), width=30)
        name_entry.pack(padx=30, pady=5)

        summary = tk.Frame(form_win, bg=self.BG_CARD, padx=20, pady=15)
        summary.pack(fill=tk.X, padx=30, pady=15)

        tk.Label(summary, text=f"Movie: {self.selected_movie[1]}",
                bg=self.BG_CARD, fg=self.TEXT_WHITE, font=("Helvetica", 11)).pack(anchor="w")
        tk.Label(summary, text=f"Seats: {', '.join(self.selected_seats)}",
                bg=self.BG_CARD, fg=self.TEXT_WHITE, font=("Helvetica", 11)).pack(anchor="w")
        tk.Label(summary, text=f"Total: ₹{int(len(self.selected_seats) * self.selected_movie[6])}",
                bg=self.BG_CARD, fg=self.ACCENT, font=("Helvetica", 14, "bold")).pack(anchor="w", pady=(5, 0))

        def confirm():
            name = name_entry.get().strip()
            if not name:
                messagebox.showwarning("Required", "Please enter your name!")
                return

            total = len(self.selected_seats) * self.selected_movie[6]
            booking_id = self.db.add_booking(
                self.selected_movie[0],
                name,
                ", ".join(self.selected_seats),
                len(self.selected_seats),
                total
            )

            messagebox.showinfo("Success!",
                f"🎉 Booking Confirmed!\n\nBooking ID: #{booking_id}\nMovie: {self.selected_movie[1]}\n"
                f"Seats: {', '.join(self.selected_seats)}\nTotal: ₹{int(total)}")
            form_win.destroy()
            self.show_bookings()

        tk.Button(form_win, text="Confirm Booking", command=confirm,
                 bg=self.SUCCESS, fg="white", font=("Helvetica", 12, "bold"),
                 padx=20, pady=10, bd=0, cursor="hand2").pack(pady=15)

    def show_bookings(self):
        self.clear_screen()

        self.current_frame = tk.Frame(self.root, bg=self.BG_DARK)
        self.current_frame.pack(fill=tk.BOTH, expand=True)

        header = tk.Frame(self.current_frame, bg=self.BG_DARK, height=60)
        header.pack(fill=tk.X, padx=20, pady=10)

        tk.Button(header, text="← Back to Movies", command=self.show_home_screen,
                 bg=self.BG_CARD, fg=self.TEXT_WHITE, font=("Helvetica", 11),
                 padx=15, pady=5, bd=0, cursor="hand2").pack(side=tk.LEFT)

        tk.Label(header, text="📋 My Bookings",
                font=("Helvetica", 22, "bold"),
                bg=self.BG_DARK, fg=self.TEXT_WHITE).pack(side=tk.LEFT, padx=20)

        table_frame = tk.Frame(self.current_frame, bg=self.BG_CARD, padx=20, pady=20)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        style = ttk.Style()
        style.configure("Custom.Treeview",
                       background=self.BG_CARD,
                       foreground=self.TEXT_WHITE,
                       fieldbackground=self.BG_CARD,
                       rowheight=35,
                       font=("Helvetica", 11))
        style.configure("Custom.Treeview.Heading",
                       background="#0f3460",
                       foreground=self.TEXT_WHITE,
                       font=("Helvetica", 12, "bold"))
        style.map("Custom.Treeview", background=[("selected", "#e94560")])

        columns = ("ID", "Movie", "Language", "Show", "Customer", "Seats", "Qty", "Amount", "Date")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                           style="Custom.Treeview", height=20)

        widths = [50, 180, 80, 80, 140, 120, 50, 80, 140]
        for col, w in zip(columns, widths):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center")

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True)

        bookings = self.db.get_all_bookings_with_movies()
        for row in bookings:
            tree.insert("", tk.END, values=row)

        total_label = tk.Label(self.current_frame,
                              text=f"Total Bookings: {len(bookings)}",
                              bg=self.BG_DARK, fg=self.TEXT_GRAY,
                              font=("Helvetica", 12))
        total_label.pack(anchor="e", padx=20, pady=5)

        query_frame = tk.Frame(self.current_frame, bg="#0f1a2e", padx=15, pady=10)
        query_frame.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(query_frame, text="SQL JOIN Query Used:",
                bg="#0f1a2e", fg=self.ACCENT, font=("Helvetica", 11, "bold")).pack(anchor="w")

        query_text = """SELECT b.booking_id, m.title AS movie_name, m.language, m.show_time,
       b.customer_name, b.seats, b.num_seats, b.total_amount, b.booking_date
FROM Booking b
INNER JOIN Movie m ON b.movie_id = m.movie_id
ORDER BY b.booking_date DESC;"""

        tk.Label(query_frame, text=query_text,
                bg="#0f1a2e", fg="#7ee787",
                font=("Courier New", 10), justify=tk.LEFT).pack(anchor="w", pady=5)

    def on_closing(self):
        self.db.close()
        self.root.destroy()


# ==================== MAIN ====================
if __name__ == "__main__":
    root = tk.Tk()
    app = BookMyShowApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()