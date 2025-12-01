import psycopg2
from psycopg2 import Error
from datetime import datetime

# Parameters for database connection
DB_NAME = "HealthAndFitnessClubDB"
DB_USER = "postgres"  
DB_PASSWORD = "postgres"
DB_HOST = "localhost"
DB_PORT = "5432"

# Connect to the PostgreSQL database
def connect_to_db():
    try:
        connection = psycopg2.connect(
            dbname = DB_NAME,
            user = DB_USER,
            password = DB_PASSWORD,
            host = DB_HOST,
            port = DB_PORT
        )
        print("Connected to the database.")
        return connection
    except Error as e:
        print(f"Failed to connect to the database: {e}")
        return None

# MEMBER FUNCTIONS 

# User Registration: Create a new member with unique email and basic profile info
def member_registration(connection, statement, email, full_name, date_of_birth, phone):
    try:
        sqlCommand = 'SELECT * FROM Members WHERE email = %s'
        statement.execute(sqlCommand, (email,))
        email_exists = statement.fetchone()

        # Don't allow duplicate emails for members
        if email_exists:
            print("\n Email already exists, registration failed")
            return False
        else:
            sqlCommand = '''INSERT INTO Members (email, full_name, date_of_birth, phone_number) VALUES (%s, %s, %s, %s)'''
            row = (email, full_name, date_of_birth, phone)
            statement.execute(sqlCommand, row)
            connection.commit()
            print("\n Member registered successfully.")
            return True
    except Error as e:
        connection.rollback()
        print(f"\n Failed to register member: {e}")
        return False

# Profile Management: Update personal details, fitness goals, and input new health metrics
def update_member_profile(connection, statement, email):
    try:
        print("\n--- Profile Management ---")
        print("1. Update phone number")
        print("2. Add fitness goal")
        print("3. Update fitness goal status")
        print("4. Add health metrics")
        
        choice = input("Enter choice (1-4): ").strip()
        
        if choice == "1":
            new_phone = input("New phone number: ")
            sqlQuery = 'UPDATE Members SET phone_number = %s WHERE email = %s'
            statement.execute(sqlQuery, (new_phone, email))
            connection.commit()
            print("Phone number updated successfully.")
            
        elif choice == "2":
            goal_desc = input("Fitness goal description (e.g., 'Lose 5kg', 'Run 5km'): ")
            sqlQuery = '''INSERT INTO FitnessGoals (member_id, goal_description) VALUES ((SELECT member_id FROM Members WHERE email = %s), %s)'''
            statement.execute(sqlQuery, (email, goal_desc))
            connection.commit()
            print("Fitness goal added successfully.")
            
        elif choice == "3":
            # Show current goals
            sqlQuery = '''SELECT goal_id, goal_description, achieved FROM FitnessGoals WHERE member_id = (SELECT member_id FROM Members WHERE email = %s)'''
            statement.execute(sqlQuery, (email,))
            goals = statement.fetchall()
            
            if goals:
                print("\nYour fitness goals:")
                for goal in goals:
                    if goal[2]:
                        status = "ACHIEVED"
                    else:
                        status = "IN PROGRESS"
                    print(f"ID: {goal[0]} - {goal[1]} [{status}]")
                
                goal_id = input("Enter goal ID to toggle status: ")
                sqlQuery = '''UPDATE FitnessGoals SET achieved = NOT achieved WHERE goal_id = %s AND member_id = (SELECT member_id FROM Members WHERE email = %s)'''
                statement.execute(sqlQuery, (goal_id, email))
                connection.commit()
                print("Goal status updated.")
            else:
                print("No fitness goals found.")
                
        elif choice == "4":
            weight = input("Weight (kg): ")
            height = input("Height (cm): ")
            heart_rate = input("Heart rate: ")
            
            sqlQuery = '''INSERT INTO HealthMetrics (member_id, weight, height, heart_rate) VALUES ((SELECT member_id FROM Members WHERE email = %s), %s, %s, %s)'''
            statement.execute(sqlQuery, (email, weight, height, heart_rate))
            connection.commit()
            print("Health metrics recorded successfully.")
            
        return True
        
    except Error as e:
        connection.rollback()
        print(f"\n Failed to update profile: {e}")
        return False

# Dashboard: Show latest health stats, active goals, upcoming sessions
def member_dashboard(statement, email):
    try:
        print(f"\n --- Dashboard ---")
        
        # Show latest health metrics
        sqlCommand = '''SELECT weight, height, heart_rate, recorded_at 
                        FROM HealthMetrics 
                        WHERE member_id = (SELECT member_id FROM Members WHERE email = %s)
                        ORDER BY recorded_at DESC LIMIT 1'''
        statement.execute(sqlCommand, (email,))
        health_data = statement.fetchone()
        
        if health_data:
            print(f"\nLatest Health Stats:")
            print(f"  Weight: {health_data[0]} kg")
            print(f"  Height: {health_data[1]} cm") 
            print(f"  Heart Rate: {health_data[2]} bpm")
            print(f"  Recorded: {health_data[3]}")
        else:
            print("\nNo health metrics recorded yet")
        
        # Get fitness goals
        sqlCommand = '''SELECT goal_description, achieved 
                        FROM FitnessGoals 
                        WHERE member_id = (SELECT member_id FROM Members WHERE email = %s)
                        ORDER BY created_at DESC'''
        statement.execute(sqlCommand, (email,))
        goals = statement.fetchall()
        
        print(f"\nFitness Goals:")
        if goals:
            active_goals = []
            completed_goals = []
            
            for goal in goals:
                if goal[1]:  
                    completed_goals.append(goal[0])
                else:
                    active_goals.append(goal[0])
            
            if active_goals:
                print("  Active Goals:")
                for goal in active_goals:
                    print(f"    - {goal}")
            
            if completed_goals:
                print("  Completed Goals:")
                for goal in completed_goals:
                    print(f"    - {goal}")
            
            print(f"Overall: {len(active_goals)} active, {len(completed_goals)} completed")
        else:
            print("  No fitness goals set")
        
        # Get upcoming sessions
        sqlCommand = '''SELECT s.session_date, s.start_time, t.full_name 
                        FROM Sessions s 
                        JOIN Trainers t ON s.trainer_id = t.trainer_id
                        WHERE s.member_id = (SELECT member_id FROM Members WHERE email = %s)
                        AND s.session_date >= CURRENT_DATE
                        ORDER BY s.session_date, s.start_time'''
        statement.execute(sqlCommand, (email,))
        upcoming_sessions = statement.fetchall()
        
        print(f"\nUpcoming Training Sessions:")
        if upcoming_sessions:
            for session in upcoming_sessions:
                print(f"  {session[0]} at {session[1]} with {session[2]}")
        else:
            print("  No upcoming sessions")
            
    except Error as e:
        print(f"Failed to load dashboard: {e}")

# PT Session Scheduling: Book training with a trainer
def schedule_training_session(connection, statement, email, trainer_id, session_date, start_time):
    try:
        # Check if there's an available session slot with this trainer at this time
        sqlCommand = '''SELECT session_id FROM Sessions 
                        WHERE trainer_id = %s 
                        AND session_date = %s 
                        AND start_time = %s
                        AND member_id IS NULL
                        AND status = 'available' '''
        statement.execute(sqlCommand, (trainer_id, session_date, start_time))
        available_session = statement.fetchone()
        
        if not available_session:
            print("\n No available session slot with this trainer at that time")
            return False
        
        session_id = available_session[0]
        
        # Check if member already has a session at that time
        sqlCommand = '''SELECT 1 FROM Sessions 
                        WHERE member_id = (SELECT member_id FROM Members WHERE email = %s)
                        AND session_date = %s AND start_time = %s'''
        statement.execute(sqlCommand, (email, session_date, start_time))
        member_busy = statement.fetchone()
        
        if member_busy:
            print("\n You already have a session booked at that time")
            return False
        
        # Book the session by updating the available slot
        sqlCommand = '''UPDATE Sessions 
                        SET member_id = (SELECT member_id FROM Members WHERE email = %s),
                            status = 'scheduled'
                        WHERE session_id = %s'''
        statement.execute(sqlCommand, (email, session_id))
        connection.commit()
        print("\n Training session scheduled successfully!")
        return True
        
    except Error as e:
        connection.rollback()
        print(f"\n Failed to schedule session: {e}")
        return False

# TRAINER FUNCTIONS

# Set Availability: Define time windows when available for sessions or classes
def set_trainer_availability(connection, statement, trainer_email, available_date, start_time, end_time):
    try:
        sqlCommand = 'SELECT trainer_id FROM Trainers WHERE email = %s'
        statement.execute(sqlCommand, (trainer_email,))
        trainer = statement.fetchone()
        
        if not trainer:
            print("\n Trainer not found")
            return False
            
        trainer_id = trainer[0]
        
        sqlCommand = '''INSERT INTO TrainerAvailability (trainer_id, available_date, start_time, end_time, is_available)
                        VALUES (%s, %s, %s, %s, TRUE)'''
        statement.execute(sqlCommand, (trainer_id, available_date, start_time, end_time))
        connection.commit()
        print("\n Availability set successfully!")
        return True
        
    except Error as e:
        connection.rollback()
        print(f"\n Failed to set availability: {e}")
        return False

# Member Lookup: Search by name and view current goal and last metric
def search_member_profile(statement, member_name):
    try:
        # Get distinct members with their latest health metrics
        sqlCommand = '''SELECT DISTINCT ON (m.member_id) 
                        m.member_id, m.full_name, m.email, h.weight, h.height, h.recorded_at
                        FROM Members m
                        LEFT JOIN HealthMetrics h ON m.member_id = h.member_id
                        WHERE LOWER(m.full_name) = LOWER(%s)
                        ORDER BY m.member_id, h.recorded_at DESC'''
        statement.execute(sqlCommand, (member_name,))
        members = statement.fetchall()
        
        if members:
            print(f"\nFound members:")
            for member in members:
                print(f"\nName: {member[1]}")
                print(f"Email: {member[2]}")
                if member[3]:  # if weight exists
                    print(f"Latest Weight: {member[3]} kg, Height: {member[4]} cm")
                    print(f"Recorded: {member[5]}")
                
                # Get all goals for this specific member, separated by status
                sqlCommand = '''SELECT goal_description, achieved 
                                FROM FitnessGoals 
                                WHERE member_id = %s
                                ORDER BY achieved, created_at'''
                statement.execute(sqlCommand, (member[0],))
                all_goals = statement.fetchall()
                
                if all_goals:
                    active_goals = []
                    completed_goals = []
                    
                    for goal in all_goals:
                        if goal[1]:  # achieved = TRUE
                            completed_goals.append(goal[0])
                        else:  # achieved = FALSE
                            active_goals.append(goal[0])
                    
                    if active_goals:
                        print(f"\nActive Goals:")
                        for goal in active_goals:
                            print(f"  - {goal}")
                    
                    if completed_goals:
                        print(f"\nCompleted Goals:")
                        for goal in completed_goals:
                            print(f"  - {goal}")
                    
                    # Show summary
                    print(f"\nGoal Summary: {len(active_goals)} active, {len(completed_goals)} completed")
                else:
                    print("\nNo fitness goals set")
        else:
            print("\n No members found with that name")
            
    except Error as e:
        print(f"Failed to search members: {e}")

# ADMIN FUNCTIONS

# Room Booking: Assign rooms for sessions
def assign_room_to_session(connection, statement, session_id, room_id):
    try:
        # Check if room is already booked for the same date and time
        sqlCommand = '''SELECT 1 FROM Sessions 
                        WHERE room_id = %s AND session_date = (
                            SELECT session_date FROM Sessions WHERE session_id = %s) 
                            AND start_time = (
                            SELECT start_time FROM Sessions WHERE session_id = %s)'''
        statement.execute(sqlCommand, (room_id, session_id, session_id))
        conflict = statement.fetchone()
        
        if conflict:
            print("\n Room already booked at that time")
            return False
        
        sqlCommand = 'UPDATE Sessions SET room_id = %s WHERE session_id = %s'
        statement.execute(sqlCommand, (room_id, session_id))
        connection.commit()
        print("\n Room assigned to session successfully!")
        return True
        
    except Error as e:
        connection.rollback()
        print(f"\n Failed to assign room: {e}")
        return False

# Equipment Maintenance: Log issues, track repair status, associate with room/equipment
def log_equipment_issue(connection, statement, equipment_name, issue_description, room_id, staff_email):
    try:
        # Get staff_id from email
        sqlCommand = 'SELECT staff_id FROM Staff WHERE email = %s'
        statement.execute(sqlCommand, (staff_email,))
        staff = statement.fetchone()
        
        if not staff:
            print("\n Staff email not found")
            return False
            
        staff_id = staff[0]
        
        sqlCommand = '''INSERT INTO EquipmentMaintenance (equipment_name, issue_description, room_id, staff_id, reported_at, status) 
                        VALUES (%s, %s, %s, %s, NOW(), 'reported')'''
        statement.execute(sqlCommand, (equipment_name, issue_description, room_id, staff_id))
        connection.commit()
        print("\n Equipment issue logged successfully")
        return True
        
    except Error as e:
        connection.rollback()
        print(f"\n Failed to log equipment issue: {e}")
        return False

def update_equipment_status(connection, statement, equipment_id, new_status):
    try:
        sqlCommand = '''UPDATE EquipmentMaintenance 
                        SET status = %s, updated_at = NOW() 
                        WHERE equipment_id = %s'''
        statement.execute(sqlCommand, (new_status, equipment_id))
        connection.commit()
        print("\n Equipment status updated successfully!")
        return True
        
    except Error as e:
        connection.rollback()
        print(f"\n Failed to update equipment status: {e}")
        return False

def view_equipment_issues(statement):
    try:
        sqlCommand = '''SELECT e.equipment_id, e.equipment_name, e.issue_description, 
                        r.room_name, e.status, e.reported_at, e.updated_at
                        FROM EquipmentMaintenance e
                        LEFT JOIN Rooms r ON e.room_id = r.room_id
                        ORDER BY e.reported_at DESC'''
        statement.execute(sqlCommand)
        issues = statement.fetchall()
        
        print("\nEquipment Maintenance Issues:")
        if issues:
            for issue in issues:
                print(f"ID: {issue[0]}, Equipment: {issue[1]}")
                print(f"  Issue: {issue[2]}")
                print(f"  Room: {issue[3]}, Status: {issue[4]}")
                print(f"  Reported: {issue[5]}, Last Updated: {issue[6]}\n")
        else:
            print("  No equipment issues reported")
            
    except Error as e:
        print(f"Failed to load equipment issues: {e}")

# List all trainers and their details
def list_trainers(statement):
    try:
        sqlCommand = 'SELECT trainer_id, full_name, email FROM Trainers'
        statement.execute(sqlCommand)
        trainers = statement.fetchall()
        print("\nAvailable Trainers:")
        for trainer in trainers:
            print(f"ID: {trainer[0]}, Name: {trainer[1]}, Email: {trainer[2]}")
        return trainers
    except Error as e:
        print(f"Failed to list trainers: {e}")
        return []

# List all rooms and their details
def list_rooms(statement):
    try:
        sqlCommand = 'SELECT room_id, room_name, capacity FROM Rooms'
        statement.execute(sqlCommand)
        rooms = statement.fetchall()
        print("\nAvailable Rooms:")
        for room in rooms:
            print(f"ID: {room[0]}, Name: {room[1]}, Capacity: {room[2]}")
        return rooms
    except Error as e:
        print(f"Failed to list rooms: {e}")
        return []

def list_sessions(statement):
    try:
        sqlCommand = '''SELECT s.session_id, s.session_date, s.start_time, t.full_name, 
                        m.full_name as member_name, s.room_id
                        FROM Sessions s 
                        JOIN Trainers t ON s.trainer_id = t.trainer_id
                        LEFT JOIN Members m ON s.member_id = m.member_id
                        ORDER BY s.session_date, s.start_time'''
        statement.execute(sqlCommand)
        sessions = statement.fetchall()
        print("\nAll Sessions:")
        for session in sessions:
            room_info = f", Room: {session[5]}" if session[5] else ", No room assigned"
            member_info = f" with {session[4]}" if session[4] else " (Available)"
            print(f"ID: {session[0]}, {session[1]} at {session[2]}{room_info}{member_info}")
        return sessions
    except Error as e:
        print(f"Failed to list sessions: {e}")
        return []
    
# Main function to run the application
def main():
    connection = connect_to_db()
    if not connection:
        return

    statement = connection.cursor()
    
    print("\n=== HEALTH AND FITNESS CLUB MANAGEMENT SYSTEM ===")
    
    while True:
        print("\nSelect User Type:")
        print("1. Member")
        print("2. Trainer") 
        print("3. Admin Staff")
        print("4. Exit")
        
        choice = input("Enter choice (1-4): ").strip()
        
        if choice == "1":  # MEMBER 
            print("\n--- MEMBER PORTAL ---")
            member_email = input("Enter your email: ").strip()
            
            sqlCommand = 'SELECT 1 FROM Members WHERE email = %s'
            statement.execute(sqlCommand, (member_email,))
            member_exists = statement.fetchone()
            
            if not member_exists:
                print("New member detected. Please register:")
                if member_registration(connection, statement, 
                                    member_email,
                                    input("Full name: "),
                                    input("Date of birth (YYYY-MM-DD): "),
                                    input("Phone number: ")):
                    print("Registration successful!")
                else:
                    continue
            
            while True:
                print(f"\nWelcome Member {member_email}!")
                print("1. Profile Management (Update info, goals, health metrics)")
                print("2. View Dashboard") 
                print("3. Schedule Training Session")
                print("4. Back to Main Menu")
                
                member_choice = input("Enter choice (1-4): ").strip()
                
                if member_choice == "1":
                    update_member_profile(connection, statement, member_email)
                elif member_choice == "2":
                    member_dashboard(statement, member_email)
                elif member_choice == "3":
                    list_trainers(statement)
                    schedule_training_session(connection, statement, member_email,
                                            int(input("Trainer ID: ")),
                                            input("Session date (YYYY-MM-DD): "),
                                            input("Start time (HH:MM): "))
                elif member_choice == "4":
                    break
                else:
                    print("Invalid choice")
                    
        elif choice == "2":  # TRAINER 
            print("\n--- TRAINER PORTAL ---")
            trainer_email = input("Enter your email: ").strip()
            
            while True:
                print(f"\nWelcome Trainer {trainer_email}!")
                print("1. Set Availability")
                print("2. Search Member Profile")
                print("3. Back to Main Menu")
                
                trainer_choice = input("Enter choice (1-3): ").strip()
                
                if trainer_choice == "1":
                    set_trainer_availability(connection, statement, trainer_email,
                                           input("Available date (YYYY-MM-DD): "),
                                           input("Start time (HH:MM): "),
                                           input("End time (HH:MM): "))
                elif trainer_choice == "2":
                    search_member_profile(statement, input("Member name to search: "))
                elif trainer_choice == "3":
                    break
                else:
                    print("Invalid choice")
                    
        elif choice == "3":  # ADMIN 
            print("\n--- ADMIN PORTAL ---")
            
            while True:
                print("\nAdmin Functions:")
                print("1. Room Booking - Assign Room to Session")
                print("2. Equipment Maintenance - Log New Issue")
                print("3. Equipment Maintenance - Update Status")
                print("4. Equipment Maintenance - View All Issues")
                print("5. Back to Main Menu")

                admin_choice = input("Enter choice (1-5): ").strip()

                if admin_choice == "1":
                    list_sessions(statement)
                    list_rooms(statement)
                    assign_room_to_session(connection, statement,
                                        int(input("Session ID: ")),
                                        int(input("Room ID: ")))
                elif admin_choice == "2":
                    list_rooms(statement)
                    staff_email = input("Enter your staff email: ")
                    log_equipment_issue(connection, statement,
                                    input("Equipment name: "),
                                    input("Issue description: "),
                                    int(input("Room ID where located: ")),
                                    staff_email)
                elif admin_choice == "3":
                    view_equipment_issues(statement)
                    update_equipment_status(connection, statement,
                                        int(input("Equipment ID to update: ")),
                                        input("New status (reported/in progress/fixed): "))
                elif admin_choice == "4":
                    view_equipment_issues(statement)
                elif admin_choice == "5":
                    break
                else:
                    print("Invalid choice")
                    
        elif choice == "4":  # EXIT
            break
        else:
            print("Invalid choice")

    statement.close()
    connection.close()

if __name__ == "__main__":
    main()