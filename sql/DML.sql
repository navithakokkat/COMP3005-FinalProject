-- Reset all tables
DELETE FROM FitnessGoals;
DELETE FROM HealthMetrics;
DELETE FROM Sessions;
DELETE FROM TrainerAvailability;
DELETE FROM EquipmentMaintenance;
DELETE FROM Rooms;
DELETE FROM Members;
DELETE FROM Trainers;
DELETE FROM Staff;

-- Insert Members
INSERT INTO Members (email, full_name, date_of_birth, phone_number) VALUES
    ('john.doe@email.com', 'John Doe', '2001-11-15', '613-111-1001'),
    ('jane.smith@email.com', 'Jane Smith', '2005-08-12', '613-222-1002'),
    ('bob.johnson@email.com', 'Bob Johnson', '2002-12-22', '613-333-1003'),
    ('alice.thomas@email.com', 'Alice Thomas', '2004-03-18', '613-444-1004');

-- Insert Trainers
INSERT INTO Trainers (email, full_name) VALUES
    ('susan.trainer@email.com', 'Susan Smith'),
    ('alicia.trainer@email.com', 'Alicia Johnson'),
    ('fred.trainer@email.com', 'Fred Thomas');

-- Insert Staff
INSERT INTO Staff (email, full_name) VALUES
    ('peter.admin@email.com', 'Peter Thompson'),
    ('wendy.admin@email.com', 'Wendy Brown');

-- Insert Rooms
INSERT INTO Rooms (room_name, capacity) VALUES
    ('Cycling Studio', 20),
    ('Cardio Room', 15),
    ('Weight Room', 25),
    ('Yoga Studio', 20),
    ('Pilates Studio', 30);

-- Insert Trainer Availability
INSERT INTO TrainerAvailability (trainer_id, available_date, start_time, end_time) VALUES
    (1, '2025-12-01', '09:00', '11:00'),
    (1, '2025-12-01', '14:00', '16:00'),
    (2, '2025-12-01', '10:00', '12:00'),
    (2, '2025-12-02', '08:00', '10:00'),
    (3, '2025-12-01', '13:00', '15:00'),
    (3, '2025-12-03', '11:00', '13:00');

-- Insert Sessions (some booked, some available)
INSERT INTO Sessions (member_id, trainer_id, session_date, start_time, end_time, room_id, status) VALUES
    (1, 1, '2025-12-01', '09:00', '10:00', 1, 'scheduled'),
    (2, 2, '2025-12-01', '10:00', '11:00', 2, 'scheduled'),
    (NULL, 1, '2025-12-01', '14:00', '15:00', 3, 'available'),
    (NULL, 3, '2025-12-01', '13:00', '14:00', 4, 'available'),
    (3, 2, '2025-12-02', '08:00', '09:00', 1, 'scheduled');

-- Insert Health Metrics
INSERT INTO HealthMetrics (member_id, weight, height, heart_rate) VALUES
    (1, 75.5, 180.2, 72),
    (1, 74.8, 180.2, 70),
    (1, 73.2, 180.2, 68),
    (2, 65.0, 165.5, 75),
    (2, 63.5, 165.5, 73),
    (3, 82.0, 175.8, 80),
    (4, 58.5, 160.3, 78);

-- Insert Fitness Goals
INSERT INTO FitnessGoals (member_id, goal_description, achieved) VALUES
    (1, 'Lose 5kg', false),
    (1, 'Run 5km', true),
    (2, 'Reduce body fat percentage', false),
    (2, 'Do 10 pull-ups', false),
    (3, 'Gain 3kg in muscle', false),
    (4, 'Improve stamina', true),
    (4, 'Master advanced yoga poses', false);

-- Insert Equipment Maintenance Issues
INSERT INTO EquipmentMaintenance (equipment_name, issue_description, room_id, staff_id, status) VALUES
    ('Treadmill', 'Belt slipping during use', 2, 1, 'reported'),
    ('Weight Bench', 'Cushion ripping on seat', 3, 1, 'in progress'),
    ('Exercise Bike', 'Resistance not working properly', 2, 2, 'fixed'),
    ('Yoga Mats', 'Worn out', 1, 1, 'reported'),
    ('Dumbbell Rack', 'Bolts need tightening', 3, 2, 'reported');