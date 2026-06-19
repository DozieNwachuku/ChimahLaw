import json
import os
import datetime
from datetime import datetime

class StaffManagementSystem:
    def __init__(self, data_file="staff_data.json"):
        self.data_file = data_file
        self.users = {}
        self.staff_records = {}
        self.processed_payroll = []
        
        # Predefined list of 10 standard law firm roles
        self.available_roles = [
            "Manager",
            "Paralegal",
            "Front Desk",
            "Associate Attorney",
            "Senior Partner",
            "Legal Assistant",
            "Legal Intake Specialist",
            "Office Administrator",
            "Billing Clerk",
            "Law Clerk"
        ]
        
        self.load_data()
        self.initialize_defaults()

    def load_data(self):
        """Loads system state from a JSON file if it exists."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r") as f:
                    data = json.load(f)
                    self.users = data.get("users", {})
                    self.staff_records = data.get("staff_records", {})
                    self.processed_payroll = data.get("processed_payroll", [])
            except Exception as e:
                print(f"Error loading data: {e}. Starting fresh.")

    def save_data(self):
        """Persists system state to disk."""
        try:
            with open(self.data_file, "w") as f:
                json.dump({
                    "users": self.users, 
                    "staff_records": self.staff_records,
                    "processed_payroll": self.processed_payroll
                }, f, indent=4)
        except Exception as e:
            print(f"Error saving data: {e}")

    def calculate_age(self, dob_string):
        """Helper to calculate age automatically from a YYYY-MM-DD string."""
        try:
            dob = datetime.strptime(dob_string, "%Y-%m-%d")
            today = datetime.now()
            return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        except ValueError:
            return "N/A"

    def initialize_defaults(self):
        """Sets up the initial factory default temporary accounts if no data exists."""
        if not self.users:
            self.users["hr_manager"] = ["HR2026", "manager", True]
            self.users["staff"] = ["ST2026", "staff", True]
            
            # Bind tracking IDs to base defaults with added profile requirements
            self.staff_records["MGR-01"] = {
                "name": "hr_manager", 
                "hourly_rate": 50.0, 
                "role": "Manager", 
                "status": "Active",
                "termination_date": None, 
                "deductions": {"child_support": 0.0, "401k": 0.0, "other": 0.0},
                "hours_logged": 0.0, 
                "current_clock_in": None,
                "address": "100 Law Firm Way", "city": "Washington", "state": "DC", "zip_code": "20001",
                "ssn": "000-00-0000", "email": "manager@chimahlaw.com", "phone": "202-555-0143",
                "dob": "1985-05-15", "race": "Not Specified", "place_of_birth": "Washington DC, USA",
                "is_citizen": "Yes"
            }
            self.staff_records["STF-01"] = {
                "name": "staff", 
                "hourly_rate": 25.0, 
                "role": "Paralegal", 
                "status": "Active",
                "termination_date": None, 
                "deductions": {"child_support": 0.0, "401k": 0.0, "other": 0.0},
                "hours_logged": 0.0, 
                "current_clock_in": None,
                "address": "200 Legal Ave", "city": "Alexandria", "state": "VA", "zip_code": "22301",
                "ssn": "000-00-1111", "email": "staff@chimahlaw.com", "phone": "703-555-0199",
                "dob": "1994-11-22", "race": "Not Specified", "place_of_birth": "Richmond VA, USA",
                "is_citizen": "Yes"
            }
            self.save_data()

    def display_operation_hours(self):
        """Displays standard law firm operating hours."""
        print("\n" + "-"*45)
        print(" OPERATING HOURS: Mon - Fri (9:00 AM - 5:00 PM)")
        print("                  Sat - Sun (OFF)")
        print("-"*45)

    def login_flow(self):
        """Handles authentication and forces password changes for temporary accounts."""
        print("\n" + "="*40)
        print(" ============================================== ")
        print("        CHIMAHLAW LLC. STAFF TERMINAL        ")
        print("   6305 Ivy Ln Suite 350, Greenbelt, MD 20770  ")
        print("              301-900-8851   ")
        print(" ============================================== ")
        self.display_operation_hours()
        print("="*40)
        username = input("Username: ").strip()
        password = input("Password: ").strip()

        if username in self.users and self.users[username][0] == password:
            role = self.users[username][1]
            is_temp = self.users[username][2]

            if is_temp:
                print("\n[SECURITY ALERT] You are using a temporary password.")
                print("You must update your password to proceed into the system.")
                while True:
                    new_pwd = input("Enter new secure password: ").strip()
                    confirm_pwd = input("Confirm new secure password: ").strip()
                    
                    if not new_pwd:
                        print("Password cannot be blank.")
                    elif new_pwd == password:
                        print("New password cannot match your temporary password.")
                    elif new_pwd != confirm_pwd:
                        print("Passwords do not match. Try again.")
                    else:
                        self.users[username][0] = new_pwd
                        self.users[username][2] = False
                        self.save_data()
                        print("\nPassword updated successfully! Logging you in...\n")
                        break
            
            return username, role
        else:
            print("\n[ERROR] Invalid username or password.")
            return None, None

    def punch_time_clock(self, username):
        """Manages clock-in and clock-out event tracking actions."""
        emp_id = None
        for k, v in self.staff_records.items():
            if v["name"].lower().replace(" ", "_") == username.lower():
                emp_id = k
                break
        
        if not emp_id:
            print("[Error] No active database profile links found for your login user ID.")
            return

        emp = self.staff_records[emp_id]
        now = datetime.now()
        now_str = now.strftime('%Y-%m-%d %H:%M:%S')

        print(f"\n--- TIME CLOCK MANAGEMENT ({emp['name'].upper()}) ---")
        print(f"Current System Time: {now_str}")
        print("1. Clock In 📥")
        print("2. Clock Out 📤")
        choice = input("Select action: ").strip()

        if choice == "1":
            if emp.get("current_clock_in"):
                print(f"[Warning] You are already clocked in! (Since: {emp['current_clock_in']})")
            else:
                emp["current_clock_in"] = now_str
                self.save_data()
                print(f"[Success] Clocked in safely at {now_str}. Have a productive shift!")
        
        elif choice == "2":
            if not emp.get("current_clock_in"):
                print("[Error] You cannot clock out because you are not currently clocked in.")
            else:
                start_time = datetime.strptime(emp["current_clock_in"], '%Y-%m-%d %H:%M:%S')
                duration = now - start_time
                hours_worked = duration.total_seconds() / 3600.0
                
                if hours_worked < 0:
                    hours_worked = 0.0

                emp["hours_logged"] = emp.get("hours_logged", 0.0) + hours_worked
                print(f"\n[Success] Clocked out safely at {now_str}.")
                print(f"Shift Duration: {hours_worked:.2f} hours added to your payroll period profile.")
                
                emp["current_clock_in"] = None
                self.save_data()
        else:
            print("[Error] Invalid option selected.")

    def view_employee_hours_only(self, username, role):
        """Allows employees to view their hours contextually or managers to check specific profiles."""
        print("\n" + "="*45)
        print("           VIEW TIME SHEET BALANCE            ")
        print("="*45)
        
        target_id = None
        
        if role == "manager":
            choice = input("Press ENTER to see your hours, or type an Employee ID: ").strip()
            if choice:
                target_id = choice
        
        # If no profile specified or user is standard staff, extract their direct linked data map
        if not target_id:
            for k, v in self.staff_records.items():
                if v["name"].lower().replace(" ", "_") == username.lower():
                    target_id = k
                    break

        if not target_id or target_id not in self.staff_records:
            print("[Error] Target employee tracking match record not found.")
            return

        emp = self.staff_records[target_id]
        print(f" Employee Name:  {emp['name']}")
        print(f" Employee ID:    {target_id}")
        print(f" Operational Role:{emp.get('role', 'Staff').upper()}")
        print("-" * 45)
        print(f" Current Accrued Hours: {emp.get('hours_logged', 0.0):.2f} hrs")
        
        if emp.get("current_clock_in"):
            print(f" Status:               ● WORKING (Clocked in since: {emp['current_clock_in']})")
        else:
            print(f" Status:               ⚪ NOT CLOCKED IN")
        print("="*45)

    def calculate_payroll(self, hourly_rate, hours_worked, deductions, bonus=0.0):
        """Calculates pay components and applies 25% total federal/state tax breakdown."""
        REGULAR_CAP = 40.0
        OVERTIME_MULTIPLIER = 1.5

        if hours_worked <= REGULAR_CAP:
            regular_pay = hours_worked * hourly_rate
            overtime_pay = 0.0
        else:
            regular_pay = REGULAR_CAP * hourly_rate
            overtime_hours = hours_worked - REGULAR_CAP
            overtime_pay = overtime_hours * (hourly_rate * OVERTIME_MULTIPLIER)
            
        # Total baseline earnings plus structural discretionary bonus additions
        gross_pay = regular_pay + overtime_pay + bonus
        
        # Structural 25% government tax breakdown calculations evaluated on total gross base
        fed_tax = gross_pay * 0.15   # 15% Federal Income Tax
        state_tax = gross_pay * 0.10 # 10% State Income Tax
        gov_taxes = fed_tax + state_tax
        
        child_support = deductions.get("child_support", 0.0)
        k401 = deductions.get("401k", 0.0)
        other = deductions.get("other", 0.0)
        
        total_deductions = child_support + k401 + other + gov_taxes
        net_pay = max(0.0, gross_pay - total_deductions)
        
        return regular_pay, overtime_pay, gross_pay, fed_tax, state_tax, total_deductions, net_pay

    def view_all_employees(self):
        """Displays a comprehensive profile layout of all registered staff."""
        if not self.staff_records:
            print("\nNo employee profiles found in the registry database.")
            return

        for emp_id, profile in self.staff_records.items():
            status_str = profile['status']
            if status_str == "Inactive":
                status_str += " (Terminated)"
            if profile.get("current_clock_in"):
                status_str = "● WORKING"

            age = self.calculate_age(profile.get("dob", ""))

            print("\n" + "="*60)
            print(f" EMPLOYEE ID: {emp_id} | STATUS: {status_str}")
            print("="*60)
            print(f" Name:          {profile['name']}")
            print(f" Business Role: {profile.get('role', 'Staff').upper()}")
            print(f" Hourly Rate:   ${profile['hourly_rate']:.2f}/hr")
            print(f" Accrued Hours: {profile.get('hours_logged', 0.0):.2f} hrs")
            print("-"*40)
            print(f" SSN:           {profile.get('ssn', 'N/A')}")
            print(f" Email Address: {profile.get('email', 'N/A')}")
            print(f" Phone Number:  {profile.get('phone', 'N/A')}")
            print(f" Full Address:  {profile.get('address', 'N/A')}, {profile.get('city', 'N/A')}, {profile.get('state', 'N/A')} {profile.get('zip_code', 'N/A')}")
            print("-"*40)
            print(f" Date of Birth: {profile.get('dob', 'N/A')} (Age: {age})")
            print(f" Race/Ethnicity:{profile.get('race', 'N/A')}")
            print(f" Place of Birth:{profile.get('place_of_birth', 'N/A')}")
            print(f" US Citizen:    {profile.get('is_citizen', 'N/A')}")
            print("="*60)

    def process_bulk_payroll_report(self):
        """Compiles payroll directly from tracked structural time-clock hour punches."""
        print("\n==================================================")
        print("       GENERATE MASTER AUTOMATED PAYROLL REPORT    ")
        print("==================================================")
        
        active_employees = {k: v for k, v in self.staff_records.items() if v["status"] == "Active"}
        
        if not active_employees:
            print("No active employees found to process for this billing cycle.")
            return

        report_entries = []
        total_company_gross = 0.0
        total_company_net = 0.0
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        print(f"Processing time sheets for {len(active_employees)} active employee(s)...\n")

        for emp_id, emp in active_employees.items():
            hours = emp.get("hours_logged", 0.0)
            
            if emp.get("current_clock_in"):
                print(f"[ALERT] {emp['name']} (ID: {emp_id}) is currently clocked in. Missing clock-out punch.")

            # Management input loop to process discretionary bonuses per cycle
            bonus_amount = 0.0
            add_bonus = input(f"Would you like to issue a discretionary payroll bonus for {emp['name']} (ID: {emp_id})? (yes/no): ").strip().lower()
            if add_bonus in ['yes', 'y']:
                try:
                    bonus_amount = float(input(f"   Enter bonus processing amount ($): "))
                    if bonus_amount < 0:
                        print("   [Warning] Negative input treated as $0.00 baseline value.")
                        bonus_amount = 0.0
                except ValueError:
                    print("   [Error] Invalid entries. Applied default baseline of $0.00 bonus configuration.")
                    bonus_amount = 0.0

            deductions = emp.get("deductions", {"child_support": 0.0, "401k": 0.0, "other": 0.0})
            reg, ot, gross, fed_tax, state_tax, total_ded, net = self.calculate_payroll(emp["hourly_rate"], hours, deductions, bonus=bonus_amount)
            
            total_company_gross += gross
            total_company_net += net
            
            report_entries.append({
                "id": emp_id, "name": emp["name"], "hours": hours, "reg_pay": reg, "ot_pay": ot, "bonus_applied": bonus_amount, "gross_pay": gross,
                "fed_tax": fed_tax, "state_tax": state_tax,
                "child_support": deductions.get("child_support", 0.0), "401k": deductions.get("401k", 0.0),
                "other_deductions": deductions.get("other", 0.0), "total_deductions": total_ded, "net_pay": net
            })

            emp["hours_logged"] = 0.0

        payroll_run_record = {
            "run_id": f"PR-{datetime.now().strftime('%Y%m%d%H%M%S')}", "timestamp": timestamp,
            "total_gross": total_company_gross, "total_net": total_company_net, "breakdown": report_entries
        }
        self.processed_payroll.append(payroll_run_record)
        self.save_data()

        print("\n\n" + "═"*60)
        print("                  FINAL PAYROLL REPORT              ")
        print(f"Run ID: {payroll_run_record['run_id']} | Generated: {timestamp}")
        print("═"*60)
        
        for entry in report_entries:
            print(f"\nEmployee: {entry['name']} (ID: {entry['id']})")
            print(f"  └─ Total Logged Hours: {entry['hours']:.2f} hrs")
            print(f"  └─ Regular Pay:        ${entry['reg_pay']:.2f}")
            print(f"  └─ Overtime Pay (1.5x):${entry['ot_pay']:.2f}")
            print(f"  └─ Discretionary Bonus:${entry['bonus_applied']:.2f}")
            print(f"  └─ Gross Total:        ${entry['gross_pay']:.2f}")
            print(f"  └─ Deductions Applied:")
            print(f"       ├─ Federal Tax (15%):  ${entry['fed_tax']:.2f}")
            print(f"       ├─ State Tax (10%):    ${entry['state_tax']:.2f}")
            print(f"       ├─ Child Support:      ${entry['child_support']:.2f}")
            print(f"       ├─ 401k Holdback:      ${entry['401k']:.2f}")
            print(f"       └─ Other Deduct:       ${entry['other_deductions']:.2f}")
            print(f"  └─ Net Disbursed:      ${entry['net_pay']:.2f}")
            print("-" * 45)
            
        print("═"*60)
        print(f"TOTAL COMPANY GROSS EXPENDITURE: ${total_company_gross:.2f}")
        print(f"TOTAL NET PAYOUT DISBURSED:      ${total_company_net:.2f}")
        print("[Corporate Ledger] Processing complete. Logs wiped for next cycle.")
        print("═"*60 + "\n")

    def view_processed_payroll_history(self):
        """Displays historical payroll records saved to the accounting archives."""
        print("\n==================================================")
        print("         PROCESSED PAYROLL HISTORICAL LOGS        ")
        print("==================================================")
        if not self.processed_payroll:
            print("No historic processed payroll runs found in ledger archives.")
            return
        for index, run in enumerate(self.processed_payroll, start=1):
            print(f"{index}. Run ID: {run['run_id']} | Date: {run['timestamp']}")
            print(f"   ├─ Total Company Gross Payout: ${run['total_gross']:.2f}")
            print(f"   └─ Total Net Employee Payouts: ${run['total_net']:.2f}")
            print("-" * 50)

    def select_role_prompt(self):
        """Helper flow to cleanly select from the 10 core firm roles."""
        print("\n--- Available Firm Assignments ---")
        for idx, role_name in enumerate(self.available_roles, start=1):
            print(f"{idx}. {role_name}")
        
        while True:
            try:
                choice = int(input(f"Select Role Assignment (1-{len(self.available_roles)}): "))
                if 1 <= choice <= len(self.available_roles):
                    return self.available_roles[choice - 1]
                print("[Error] Please select a valid option from the list.")
            except ValueError:
                print("[Error] Please enter a structural list index number.")

    def edit_employee_role(self):
        """Allows changing an employee's clearance tier or operational role."""
        print("\n--- Edit Employee Assignment Status ---")
        emp_id = input("Enter Employee ID to update: ").strip()
        if emp_id not in self.staff_records:
            print("[Error] Employee tracking record not found.")
            return

        emp = self.staff_records[emp_id]
        current_role = emp.get("role", "Staff")
        print(f"Current role profile for {emp['name']}: {current_role}")
        
        new_role = self.select_role_prompt()

        # Update system authorization rules based on selection logic
        system_tier = "manager" if new_role == "Manager" else "staff"

        emp["role"] = new_role
        username_key = emp["name"].lower().replace(" ", "_")
        if username_key in self.users:
            self.users[username_key][1] = system_tier
            
        self.save_data()
        print(f"[Success] {emp['name']} updated to {new_role.upper()} ({system_tier.upper()}) portal tier status.")

    def edit_employee_hours(self):
        """Explicit administrative feature allowing manual overriding of tracked hours."""
        print("\n--- Edit Employee Hours Logged ---")
        emp_id = input("Enter Employee ID to update: ").strip()
        if emp_id not in self.staff_records:
            print("[Error] Employee tracking record not found.")
            return

        emp = self.staff_records[emp_id]
        print(f"Employee Account: {emp['name']}")
        print(f"Current Logged Unprocessed Hours: {emp.get('hours_logged', 0.0):.2f} hrs")
        
        try:
            new_hours = float(input("Enter new manual baseline structural hours value: "))
            if new_hours < 0:
                print("[Error] Total hours logged cannot drop below zero.")
                return
            
            emp["hours_logged"] = new_hours
            self.save_data()
            print(f"[Success] Balance adjustments processed! New profile total: {new_hours:.2f} hrs.")
        except ValueError:
            print("[Error] Invalid entry. Numerical float configurations only.")

    def add_employee(self):
        """Adds a complete employee profile with structural demographics to tracking system."""
        print("\n--- Add New Employee Profile ---")
        emp_id = input("Assign Employee ID: ").strip()
        if not emp_id or emp_id in self.staff_records:
            print("[Error] Invalid or duplicate Employee ID assignment.")
            return
        
        name = input("Full Name: ").strip()
        if not name: return

        # Select custom role configuration from 10 functional units
        assigned_role = self.select_role_prompt()
        system_tier = "manager" if assigned_role == "Manager" else "staff"

        # Contact and Core HR Identifiers
        ssn = input("Social Security Number (SSN): ").strip()
        email = input("Email Address: ").strip()
        phone = input("Phone Number: ").strip()
        
        # Split Address Fields
        address = input("Street Address: ").strip()
        city = input("City: ").strip()
        state = input("State: ").strip()
        zip_code = input("Zip Code: ").strip()
        
        # Bio / Compliance Fields
        dob = input("Date of Birth (YYYY-MM-DD): ").strip()
        race = input("Race/Ethnicity: ").strip()
        place_of_birth = input("Place of Birth (City/State/Country): ").strip()
        
        # Citizenship Check
        citizen_input = input("Is this person a US Citizen? (yes/no): ").lower().strip()
        is_citizen = "Yes" if citizen_input in ["yes", "y"] else "No"

        try:
            rate = float(input("Hourly Pay Rate ($): "))
            if rate <= 0: return
        except ValueError:
            print("[Error] Invalid numeric payment rate assigned.")
            return

        # Deductions Setups
        deductions = {"child_support": 0.0, "401k": 0.0, "other": 0.0}
        if input("Does this individual owe active Child Support? (yes/no): ").lower() == 'yes':
            deductions["child_support"] = float(input("   Enter amount ($): "))
        if input("Set up voluntary 401k contribution amount? (yes/no): ").lower() == 'yes':
            deductions["401k"] = float(input("   Enter amount ($): "))
        if input("Are there any other standard deductions? (yes/no): ").lower() == 'yes':
            deductions["other"] = float(input("   Enter amount ($): "))

        # Write Comprehensive Directory Profile Dictionary Map
        self.staff_records[emp_id] = {
            "name": name, "hourly_rate": rate, "role": assigned_role, "status": "Active",
            "termination_date": None, "deductions": deductions, "hours_logged": 0.0, "current_clock_in": None,
            "address": address, "city": city, "state": state, "zip_code": zip_code,
            "ssn": ssn, "email": email, "phone": phone, "dob": dob, "race": race,
            "place_of_birth": place_of_birth, "is_citizen": is_citizen
        }
        
        username_key = name.lower().replace(" ", "_")
        self.users[username_key] = ["ST2026", system_tier, True]
        self.save_data()
        print(f"[Success] Profile created for {name} as {assigned_role}. User ID: '{username_key}'")

    def terminate_employee(self):
        """Changes employee status to Inactive and logs termination metadata."""
        print("\n--- Terminate Employee Record ---")
        emp_id = input("Enter Employee ID to terminate: ").strip()
        if emp_id not in self.staff_records: return
        emp = self.staff_records[emp_id]
        if input(f"Are you sure you want to terminate {emp['name']}? (yes/no): ").lower() == 'yes':
            emp["status"] = "Inactive"
            emp["termination_date"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.save_data()
            print(f"[Success] {emp['name']} set to Inactive.")

    def run(self):
        """Core execution cycle managing system routing panels."""
        username, role = self.login_flow()
        if not username:
            return

        while True:
            print(f"\n===== SYSTEM PORTAL ({role.upper()}: {username}) =====")
            print("1. View All Employees")
            print("2. Punch Time Clock (Clock In / Out) ⏰")
            print("3. View Employee Logged Hours Only ⏳")
            print("4. View Processed Payroll History")
            
            if role == "manager":
                print("5. Run Bulk Payroll & Reset Time Sheets 💵")
                print("6. Add New Employee Profile")
                print("7. Edit Employee Role Tier Status")
                print("8. Edit Employee Hours Logged ✏️")
                print("9. Terminate Employee Record")
                
            print("10. Exit System")
            choice = input("Select an option: ").strip()
            
            if choice == "1":
                self.view_all_employees()
            elif choice == "2":
                self.punch_time_clock(username)
            elif choice == "3":
                self.view_employee_hours_only(username, role)
            elif choice == "4":
                self.view_processed_payroll_history()
            elif choice == "5" and role == "manager":
                self.process_bulk_payroll_report()
            elif choice == "6" and role == "manager":
                self.add_employee()
            elif choice == "7" and role == "manager":
                self.edit_employee_role()
            elif choice == "8" and role == "manager":
                self.edit_employee_hours()
            elif choice == "9" and role == "manager":
                self.terminate_employee()
            elif choice == "10" or (choice in ["5","6","7","8","9"] and role != "manager"):
                print("Safely disconnecting session. Goodbye.")
                break
            else:
                print("[Error] Invalid choice or inadequate privileges.")

if __name__ == "__main__":
    system = StaffManagementSystem()
    system.run()