-- Members Table
CREATE TABLE Members (
    member_id SERIAL PRIMARY KEY,
    email VARCHAR(100) UNIQUE NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL,
    phone_number VARCHAR(20),
    registration_date TIMESTAMP DEFAULT NOW()
);

-- Trainers Table
CREATE TABLE Trainers (
    trainer_id SERIAL PRIMARY KEY,
    email VARCHAR(100) UNIQUE NOT NULL,
    full_name VARCHAR(100) NOT NULL
);

-- Staff Table
CREATE TABLE Staff (
    staff_id SERIAL PRIMARY KEY,
    email VARCHAR(100) UNIQUE NOT NULL,
    full_name VARCHAR(100) NOT NULL
);

-- HealthMetrics Table
CREATE TABLE HealthMetrics (
    metric_id SERIAL PRIMARY KEY,
    member_id INTEGER NOT NULL,
    weight DECIMAL(5,2),
    height DECIMAL(5,2),
    heart_rate INTEGER,
    recorded_at TIMESTAMP DEFAULT NOW(),
    FOREIGN KEY (member_id) REFERENCES Members(member_id) ON DELETE CASCADE,
    CHECK (weight > 0),
    CHECK (height > 0),
    CHECK (heart_rate > 0)
);

-- FitnessGoals Table
CREATE TABLE FitnessGoals (
    goal_id SERIAL PRIMARY KEY,
    member_id INTEGER NOT NULL,
    goal_description VARCHAR(100) NOT NULL,
    achieved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    FOREIGN KEY (member_id) REFERENCES Members(member_id) ON DELETE CASCADE
);

-- TrainerAvailability Table
CREATE TABLE TrainerAvailability (
    availability_id SERIAL PRIMARY KEY,
    trainer_id INTEGER NOT NULL,
    available_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    is_available BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (trainer_id) REFERENCES Trainers(trainer_id) ON DELETE CASCADE
);

-- Rooms Table
CREATE TABLE Rooms (
    room_id SERIAL PRIMARY KEY,
    room_name VARCHAR(50) NOT NULL,
    capacity INTEGER NOT NULL,
    available BOOLEAN DEFAULT TRUE
);

-- Sessions Table
CREATE TABLE Sessions (
    session_id SERIAL PRIMARY KEY,
    member_id INTEGER,
    trainer_id INTEGER NOT NULL,
    session_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    room_id INTEGER,
    status VARCHAR(20) DEFAULT 'scheduled',
    FOREIGN KEY (member_id) REFERENCES Members(member_id) ON DELETE SET NULL,
    FOREIGN KEY (trainer_id) REFERENCES Trainers(trainer_id) ON DELETE CASCADE,
    FOREIGN KEY (room_id) REFERENCES Rooms(room_id) ON DELETE SET NULL
);

-- EquipmentMaintenance Table
CREATE TABLE EquipmentMaintenance (
    equipment_id SERIAL PRIMARY KEY,
    equipment_name VARCHAR(100) NOT NULL,
    issue_description TEXT NOT NULL,
    room_id INTEGER NOT NULL,
    staff_id INTEGER NOT NULL,
    status VARCHAR(20) DEFAULT 'reported',
    reported_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP,
    FOREIGN KEY (room_id) REFERENCES Rooms(room_id) ON DELETE SET NULL,
    FOREIGN KEY (staff_id) REFERENCES Staff(staff_id) ON DELETE CASCADE
);

-- MemberDashboard View 
CREATE VIEW MemberDashboardView AS
SELECT 
    m.member_id,
    m.full_name,
    m.email,
    h.weight AS latest_weight,
    h.height AS latest_height,
    h.heart_rate AS latest_heart_rate,
    h.recorded_at AS last_metric_date,
    COUNT(s.session_id) AS upcoming_sessions_count,
    (SELECT COUNT(*) FROM FitnessGoals fg WHERE fg.member_id = m.member_id AND fg.achieved = FALSE) AS active_goals_count,
    (SELECT COUNT(*) FROM FitnessGoals fg WHERE fg.member_id = m.member_id AND fg.achieved = TRUE) AS achieved_goals_count
FROM Members m
LEFT JOIN HealthMetrics h ON m.member_id = h.member_id 
    AND h.recorded_at = (SELECT MAX(recorded_at) FROM HealthMetrics h2 WHERE h2.member_id = m.member_id)
LEFT JOIN Sessions s ON m.member_id = s.member_id 
    AND s.session_date >= CURRENT_DATE
GROUP BY m.member_id, m.full_name, m.email, h.weight, h.height, h.heart_rate, h.recorded_at;

-- PreventDoubleBooking Trigger
CREATE OR REPLACE FUNCTION prevent_double_booking()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.room_id IS NOT NULL THEN
        IF EXISTS (
            SELECT 1 FROM Sessions 
            WHERE room_id = NEW.room_id 
            AND session_date = NEW.session_date 
            AND start_time = NEW.start_time
            AND session_id != NEW.session_id
        ) THEN
            RAISE EXCEPTION 'Room already booked for this date and time';
        END IF;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER prevent_double_booking_trigger
    BEFORE INSERT OR UPDATE ON Sessions
    FOR EACH ROW
    EXECUTE FUNCTION prevent_double_booking();

-- Indexes
CREATE INDEX idx_member_email ON Members(email);
CREATE INDEX idx_sessions_date_time ON Sessions(session_date, start_time);
CREATE INDEX idx_health_metrics_date ON HealthMetrics(recorded_at);
CREATE INDEX idx_trainer_availability ON TrainerAvailability(trainer_id, available_date);
CREATE INDEX idx_fitness_goals_member ON FitnessGoals(member_id, achieved);