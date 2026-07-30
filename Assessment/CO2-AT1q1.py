import tkinter as tk
from tkinter import ttk, messagebox
import psycopg2
from psycopg2 import sql
from datetime import date


# ==================== DATABASE CONFIGURATION ====================
DB_CONFIG = {
    'dbname': 'hospital_db',
    'user': 'postgres',   # <-- CHANGE THIS
    'host': '172.27.193.160',
    'port': '5432'
}


# ==================== DATABASE CLASS ====================
class Database:
    def __init__(self):
        self.conn = None
        self.cursor = None

    def connect(self):
        """Establish connection to PostgreSQL."""
        try:
            self.conn = psycopg2.connect(**DB_CONFIG)
            self.cursor = self.conn.cursor()
            return True
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to connect to database:\n{e}")
            return False

    def create_table(self):
        """Create the Patient table if it doesn't exist."""
        query = """
        CREATE TABLE IF NOT EXISTS Patient (
            patient_id      SERIAL PRIMARY KEY,
            name            VARCHAR(100) NOT NULL,
            age             INTEGER CHECK (age > 0 AND age < 150),
            gender          VARCHAR(10) CHECK (gender IN ('Male', 'Female', 'Other')),
            address         VARCHAR(255),
            phone           VARCHAR(15) UNIQUE,
            disease         VARCHAR(100),
            doctor_name     VARCHAR(100),
            admission_date  DATE NOT NULL DEFAULT CURRENT_DATE,
            discharge_date  DATE,
            status          VARCHAR(20) DEFAULT 'Admitted' 
                            CHECK (status IN ('Admitted', 'Discharged'))
        );
        """
        self.cursor.execute(query)
        self.conn.commit()

    def insert_patient(self, name, age, gender, address, phone, disease, doctor):
        """Insert a new patient record."""
        query = """
            INSERT INTO Patient (name, age, gender, address, phone, disease, doctor_name)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING patient_id;
        """
        self.cursor.execute(query, (name, age, gender, address, phone, disease, doctor))
        patient_id = self.cursor.fetchone()[0]
        self.conn.commit()
        return patient_id

    def update_address(self, patient_id, new_address):
        """Update address of a specified patient."""
        query = "UPDATE Patient SET address = %s WHERE patient_id = %s;"
        self.cursor.execute(query, (new_address, patient_id))
        self.conn.commit()
        return self.cursor.rowcount  # Returns number of rows affected

    def delete_patient(self, patient_id):
        """Delete record of a discharged patient."""
        # First check if patient exists and is discharged
        self.cursor.execute("SELECT status FROM Patient WHERE patient_id = %s;", (patient_id,))
        result = self.cursor.fetchone()
        
        if result is None:
            return "not_found"
        if result[0] != 'Discharged':
            return "not_discharged"
        
        query = "DELETE FROM Patient WHERE patient_id = %s;"
        self.cursor.execute(query, (patient_id,))
        self.conn.commit()
        return "deleted"

    def discharge_patient(self, patient_id):
        """Mark a patient as discharged."""
        query = """
            UPDATE Patient 
            SET status = 'Discharged', discharge_date = %s 
            WHERE patient_id = %s;
        """
        self.cursor.execute(query, (date.today(), patient_id))
        self.conn.commit()
        return self.cursor.rowcount

    def get_all_patients(self):
        """Fetch all remaining patient records."""
        self.cursor.execute("""
            SELECT patient_id, name, age, gender, address, phone, 
                   disease, doctor_name, admission_date, status 
            FROM Patient 
            ORDER BY patient_id;
        """)
        return self.cursor.fetchall()

    def close(self):
        """Close database connection."""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()


# ==================== GUI CLASS ====================
class HospitalApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Hospital Patient Record System")
        self.root.geometry("1050x650")
        self.root.configure(bg="#e8f4f8")

        self.db = Database()
        
        # Connect to database and create table
        if not self.db.connect():
            self.root.destroy()
            return
        
        self.db.create_table()

        # Title
        title = tk.Label(
            root, 
            text="🏥 Hospital Patient Record System", 
            font=("Helvetica", 20, "bold"), 
            bg="#2c3e50", 
            fg="white",
            pady=10
        )
        title.pack(fill=tk.X)

        # Main Frame
        main_frame = tk.Frame(root, bg="#e8f4f8")
        main_frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        # ========== LEFT: Input Form ==========
        form_frame = tk.LabelFrame(
            main_frame, 
            text="Patient Registration", 
            font=("Helvetica", 12, "bold"),
            bg="#ffffff", 
            fg="#2c3e50",
            padx=15, 
            pady=15
        )
        form_frame.grid(row=0, column=0, sticky="nw", padx=5)

        # Form Fields
        self.fields = {}
        labels = [
            ("Name:", "name"),
            ("Age:", "age"),
            ("Gender:", "gender"),
            ("Address:", "address"),
            ("Phone:", "phone"),
            ("Disease:", "disease"),
            ("Doctor:", "doctor")
        ]

        for i, (label_text, key) in enumerate(labels):
            tk.Label(form_frame, text=label_text, bg="#ffffff", font=("Helvetica", 10)).grid(
                row=i, column=0, sticky="w", pady=5
            )
            
            if key == "gender":
                self.fields[key] = ttk.Combobox(
                    form_frame, 
                    values=["Male", "Female", "Other"], 
                    state="readonly", 
                    width=27
                )
                self.fields[key].set("Male")
            else:
                self.fields[key] = tk.Entry(form_frame, width=30, font=("Helvetica", 10))
            
            self.fields[key].grid(row=i, column=1, pady=5, padx=5)

        # Buttons
        btn_frame = tk.Frame(form_frame, bg="#ffffff")
        btn_frame.grid(row=7, column=0, columnspan=2, pady=15)

        tk.Button(
            btn_frame, 
            text="➕ Add Patient", 
            command=self.add_patient,
            bg="#27ae60", 
            fg="white", 
            font=("Helvetica", 10, "bold"),
            width=15
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            btn_frame, 
            text="🔄 Refresh List", 
            command=self.load_patients,
            bg="#3498db", 
            fg="white", 
            font=("Helvetica", 10, "bold"),
            width=15
        ).pack(side=tk.LEFT, padx=5)

        # ========== MIDDLE: Operations ==========
        ops_frame = tk.LabelFrame(
            main_frame, 
            text="Operations", 
            font=("Helvetica", 12, "bold"),
            bg="#ffffff", 
            fg="#2c3e50",
            padx=15, 
            pady=15
        )
        ops_frame.grid(row=0, column=1, sticky="nw", padx=5)

        # Update Address
        tk.Label(ops_frame, text="Update Address", bg="#ffffff", font=("Helvetica", 11, "bold"), fg="#e67e22").pack(pady=(0,5))
        
        tk.Label(ops_frame, text="Patient ID:", bg="#ffffff").pack(anchor="w")
        self.update_id = tk.Entry(ops_frame, width=25)
        self.update_id.pack(pady=2)

        tk.Label(ops_frame, text="New Address:", bg="#ffffff").pack(anchor="w")
        self.new_address = tk.Entry(ops_frame, width=25)
        self.new_address.pack(pady=2)

        tk.Button(
            ops_frame, 
            text="✏️ Update Address", 
            command=self.update_address,
            bg="#f39c12", 
            fg="white", 
            font=("Helvetica", 10, "bold"),
            width=18
        ).pack(pady=10)

        tk.Frame(ops_frame, bg="#bdc3c7", height=2).pack(fill=tk.X, pady=5)

        # Discharge Patient
        tk.Label(ops_frame, text="Discharge Patient", bg="#ffffff", font=("Helvetica", 11, "bold"), fg="#9b59b6").pack(pady=(5,5))
        
        tk.Label(ops_frame, text="Patient ID:", bg="#ffffff").pack(anchor="w")
        self.discharge_id = tk.Entry(ops_frame, width=25)
        self.discharge_id.pack(pady=2)

        tk.Button(
            ops_frame, 
            text="🏥 Discharge", 
            command=self.discharge_patient,
            bg="#9b59b6", 
            fg="white", 
            font=("Helvetica", 10, "bold"),
            width=18
        ).pack(pady=10)

        tk.Frame(ops_frame, bg="#bdc3c7", height=2).pack(fill=tk.X, pady=5)

        # Delete Discharged Patient
        tk.Label(ops_frame, text="Delete Discharged Patient", bg="#ffffff", font=("Helvetica", 11, "bold"), fg="#c0392b").pack(pady=(5,5))
        
        tk.Label(ops_frame, text="Patient ID:", bg="#ffffff").pack(anchor="w")
        self.delete_id = tk.Entry(ops_frame, width=25)
        self.delete_id.pack(pady=2)

        tk.Button(
            ops_frame, 
            text="🗑️ Delete Record", 
            command=self.delete_patient,
            bg="#c0392b", 
            fg="white", 
            font=("Helvetica", 10, "bold"),
            width=18
        ).pack(pady=10)

        # ========== RIGHT: Patient Records Table ==========
        table_frame = tk.LabelFrame(
            main_frame, 
            text="Patient Records", 
            font=("Helvetica", 12, "bold"),
            bg="#ffffff", 
            fg="#2c3e50",
            padx=10, 
            pady=10
        )
        table_frame.grid(row=0, column=2, sticky="nsew", padx=5)
        main_frame.columnconfigure(2, weight=1)
        main_frame.rowconfigure(0, weight=1)

        # Treeview (Table)
        columns = ("ID", "Name", "Age", "Gender", "Address", "Phone", "Disease", "Doctor", "Admitted", "Status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=22)

        col_widths = [40, 100, 40, 60, 120, 90, 100, 100, 90, 70]
        for col, width in zip(columns, col_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor="center")

        # Scrollbars
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        # Status Bar
        self.status = tk.Label(
            root, 
            text="Ready", 
            bd=1, 
            relief=tk.SUNKEN, 
            anchor=tk.W, 
            bg="#ecf0f1", 
            font=("Helvetica", 9)
        )
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

        # Load initial data
        self.load_patients()

    # ==================== BUTTON HANDLERS ====================

    def add_patient(self):
        """Insert a new patient record."""
        try:
            name = self.fields["name"].get().strip()
            age = self.fields["age"].get().strip()
            gender = self.fields["gender"].get()
            address = self.fields["address"].get().strip()
            phone = self.fields["phone"].get().strip()
            disease = self.fields["disease"].get().strip()
            doctor = self.fields["doctor"].get().strip()

            # Validation
            if not all([name, age, address, phone, disease, doctor]):
                messagebox.showwarning("Validation Error", "All fields are required!")
                return
            
            if not age.isdigit() or not (0 < int(age) < 150):
                messagebox.showwarning("Validation Error", "Age must be a number between 1 and 149!")
                return

            patient_id = self.db.insert_patient(name, int(age), gender, address, phone, disease, doctor)
            messagebox.showinfo("Success", f"Patient added successfully!\nPatient ID: {patient_id}")
            
            # Clear form
            for key in self.fields:
                if key != "gender":
                    self.fields[key].delete(0, tk.END)
            
            self.load_patients()
            self.status.config(text=f"Added patient ID: {patient_id}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to add patient:\n{e}")

    def update_address(self):
        """Update address of a specified patient."""
        try:
            pid = self.update_id.get().strip()
            new_addr = self.new_address.get().strip()

            if not pid or not new_addr:
                messagebox.showwarning("Validation Error", "Patient ID and New Address are required!")
                return
            
            if not pid.isdigit():
                messagebox.showwarning("Validation Error", "Patient ID must be a number!")
                return

            rows = self.db.update_address(int(pid), new_addr)
            if rows == 0:
                messagebox.showwarning("Not Found", f"No patient found with ID: {pid}")
            else:
                messagebox.showinfo("Success", f"Address updated for Patient ID: {pid}")
                self.update_id.delete(0, tk.END)
                self.new_address.delete(0, tk.END)
                self.load_patients()
                self.status.config(text=f"Updated address for patient ID: {pid}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to update address:\n{e}")

    def discharge_patient(self):
        """Mark a patient as discharged."""
        try:
            pid = self.discharge_id.get().strip()
            
            if not pid:
                messagebox.showwarning("Validation Error", "Patient ID is required!")
                return
            
            if not pid.isdigit():
                messagebox.showwarning("Validation Error", "Patient ID must be a number!")
                return

            rows = self.db.discharge_patient(int(pid))
            if rows == 0:
                messagebox.showwarning("Not Found", f"No patient found with ID: {pid}")
            else:
                messagebox.showinfo("Success", f"Patient ID {pid} has been discharged.")
                self.discharge_id.delete(0, tk.END)
                self.load_patients()
                self.status.config(text=f"Discharged patient ID: {pid}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to discharge patient:\n{e}")

    def delete_patient(self):
        """Delete record of a discharged patient."""
        try:
            pid = self.delete_id.get().strip()
            
            if not pid:
                messagebox.showwarning("Validation Error", "Patient ID is required!")
                return
            
            if not pid.isdigit():
                messagebox.showwarning("Validation Error", "Patient ID must be a number!")
                return

            result = self.db.delete_patient(int(pid))
            
            if result == "not_found":
                messagebox.showwarning("Not Found", f"No patient found with ID: {pid}")
            elif result == "not_discharged":
                messagebox.showwarning(
                    "Cannot Delete", 
                    f"Patient ID {pid} is not discharged yet.\nOnly discharged patients can be deleted."
                )
            else:
                messagebox.showinfo("Success", f"Patient ID {pid} record deleted successfully.")
                self.delete_id.delete(0, tk.END)
                self.load_patients()
                self.status.config(text=f"Deleted patient ID: {pid}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete patient:\n{e}")

    def load_patients(self):
        """Display all remaining patient records in the table."""
        # Clear existing rows
        for row in self.tree.get_children():
            self.tree.delete(row)

        try:
            patients = self.db.get_all_patients()
            for patient in patients:
                # Color coding based on status
                tag = "discharged" if patient[9] == "Discharged" else "admitted"
                self.tree.insert("", tk.END, values=patient, tags=(tag,))

            self.tree.tag_configure("admitted", background="#d5f5e3")
            self.tree.tag_configure("discharged", background="#fadbd8")

            self.status.config(text=f"Total patients: {len(patients)}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load patients:\n{e}")

    def on_closing(self):
        """Clean up on window close."""
        self.db.close()
        self.root.destroy()


# ==================== MAIN ====================
if __name__ == "__main__":
    root = tk.Tk()
    app = HospitalApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()