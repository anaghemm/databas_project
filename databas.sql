CREATE DATABASE IF NOT EXISTS primary_care_db;
USE primary_care_db;


CREATE TABLE IF NOT EXISTS Doctor (
    Doctor_ID       INT AUTO_INCREMENT PRIMARY KEY,
    First_Name      VARCHAR(50)  NOT NULL,
    Last_Name       VARCHAR(50)  NOT NULL,
    Specialization  VARCHAR(100) NOT NULL,
    License_Number  VARCHAR(30)  UNIQUE NOT NULL,
    Phone           VARCHAR(20),
    Email           VARCHAR(100)
);


CREATE TABLE IF NOT EXISTS Nurse (
    Nurse_ID    INT AUTO_INCREMENT PRIMARY KEY,
    First_Name  VARCHAR(50) NOT NULL,
    Last_Name   VARCHAR(50) NOT NULL,
    Shift       ENUM('Morning', 'Afternoon', 'Night') NOT NULL,
    Phone       VARCHAR(20),
    Email       VARCHAR(100)
);


CREATE TABLE IF NOT EXISTS Patient (
    Patient_ID        INT AUTO_INCREMENT PRIMARY KEY,
    Personnummer      VARCHAR(12)  UNIQUE NOT NULL,
    First_Name        VARCHAR(50)  NOT NULL,
    Last_Name         VARCHAR(50)  NOT NULL,
    Date_of_Birth     DATE         NOT NULL,
    Phone             VARCHAR(20),
    Email             VARCHAR(100),
    Address           VARCHAR(200),
    Emergency_Contact VARCHAR(100)
);


CREATE TABLE IF NOT EXISTS Visit (
    Visit_ID    INT AUTO_INCREMENT PRIMARY KEY,
    Visit_Date  DATE        NOT NULL,
    Visit_Time  TIME        NOT NULL,
    Reason      VARCHAR(200) NOT NULL,
    Status      ENUM('Registered', 'Completed', 'No-show') DEFAULT 'Registered',
    Patient_ID  INT NOT NULL,
    Doctor_ID   INT NOT NULL,
    Nurse_ID    INT,
    FOREIGN KEY (Patient_ID) REFERENCES Patient(Patient_ID) ON DELETE CASCADE,
    FOREIGN KEY (Doctor_ID)  REFERENCES Doctor(Doctor_ID)   ON DELETE CASCADE,
    FOREIGN KEY (Nurse_ID)   REFERENCES Nurse(Nurse_ID)     ON DELETE SET NULL
);


CREATE TABLE IF NOT EXISTS Journal_Entry (
    Entry_ID        INT AUTO_INCREMENT PRIMARY KEY,
    Entry_Date      DATE         NOT NULL,
    Anamnesis       TEXT,
    Diagnosis       VARCHAR(300),
    Treatment_Plan  TEXT,
    Notes           TEXT,
    Visit_ID        INT UNIQUE NOT NULL,
    Doctor_ID       INT NOT NULL,
    Patient_ID      INT NOT NULL,
    FOREIGN KEY (Visit_ID)   REFERENCES Visit(Visit_ID)     ON DELETE CASCADE,
    FOREIGN KEY (Doctor_ID)  REFERENCES Doctor(Doctor_ID)   ON DELETE CASCADE,
    FOREIGN KEY (Patient_ID) REFERENCES Patient(Patient_ID) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Referral (
    Referral_ID  INT AUTO_INCREMENT PRIMARY KEY,
    Referral_Date DATE         NOT NULL,
    Referred_To  VARCHAR(150)  NOT NULL,
    Reason       VARCHAR(300)  NOT NULL,
    Status       ENUM('Pending', 'Accepted', 'Completed', 'Rejected') DEFAULT 'Pending',
    Patient_ID   INT NOT NULL,
    Doctor_ID    INT NOT NULL,
    FOREIGN KEY (Patient_ID) REFERENCES Patient(Patient_ID) ON DELETE CASCADE,
    FOREIGN KEY (Doctor_ID)  REFERENCES Doctor(Doctor_ID)   ON DELETE CASCADE
);


CREATE TABLE IF NOT EXISTS Lab_Test (
    Test_ID     INT AUTO_INCREMENT PRIMARY KEY,
    Test_Name   VARCHAR(150)  NOT NULL,
    Test_Date   DATE          NOT NULL,
    Result      VARCHAR(300)  DEFAULT NULL,
    Status      ENUM('Ordered', 'In Progress', 'Completed') DEFAULT 'Ordered',
    Patient_ID  INT NOT NULL,
    Doctor_ID   INT NOT NULL,
    FOREIGN KEY (Patient_ID) REFERENCES Patient(Patient_ID) ON DELETE CASCADE,
    FOREIGN KEY (Doctor_ID)  REFERENCES Doctor(Doctor_ID)   ON DELETE CASCADE
);


CREATE TABLE IF NOT EXISTS Prescription (
    Prescription_ID  INT AUTO_INCREMENT PRIMARY KEY,
    Prescription_Date DATE         NOT NULL,
    Drug_Name        VARCHAR(150)  NOT NULL,
    Dosage           VARCHAR(100)  NOT NULL,
    Duration         VARCHAR(100)  NOT NULL,
    Instructions     TEXT,
    Patient_ID       INT NOT NULL,
    Doctor_ID        INT NOT NULL,
    FOREIGN KEY (Patient_ID) REFERENCES Patient(Patient_ID) ON DELETE CASCADE,
    FOREIGN KEY (Doctor_ID)  REFERENCES Doctor(Doctor_ID)   ON DELETE CASCADE
);



DELIMITER //
CREATE TRIGGER create_journal_on_visit
AFTER INSERT ON Visit
FOR EACH ROW
BEGIN
    INSERT INTO Journal_Entry (Entry_Date, Anamnesis, Diagnosis, Treatment_Plan, Notes, Visit_ID, Doctor_ID, Patient_ID)
    VALUES (NEW.Visit_Date, '', '', '', 'Journal entry created automatically upon visit registration.', NEW.Visit_ID, NEW.Doctor_ID, NEW.Patient_ID);
END //
DELIMITER ;



DELIMITER //
CREATE PROCEDURE UpdateLabResult(
    IN p_test_id   INT,
    IN p_result    VARCHAR(300),
    IN p_status    VARCHAR(50)
)
BEGIN
    UPDATE Lab_Test
    SET Result = p_result,
        Status = p_status
    WHERE Test_ID = p_test_id;
END //
DELIMITER ;


DELIMITER //
CREATE FUNCTION GetPatientAge(p_dob DATE)
RETURNS INT
DETERMINISTIC
BEGIN
    RETURN TIMESTAMPDIFF(YEAR, p_dob, CURDATE());
END //
DELIMITER ;


-- Query 1: Journal entries for a patient (3-way JOIN)
SELECT j.Entry_ID, j.Entry_Date, j.Diagnosis, j.Treatment_Plan,
       d.First_Name AS Doctor_First, d.Last_Name AS Doctor_Last,
       v.Reason AS Visit_Reason
FROM Journal_Entry j
JOIN Doctor d ON j.Doctor_ID = d.Doctor_ID
JOIN Visit  v ON j.Visit_ID  = v.Visit_ID
WHERE j.Patient_ID = 1
ORDER BY j.Entry_Date DESC;


-- Query 2: All referrals, pending sorted first (multi-table JOIN)
SELECT r.Referral_ID, r.Referral_Date, r.Referred_To, r.Reason, r.Status,
       p.First_Name AS Patient_First, p.Last_Name AS Patient_Last,
       d.First_Name AS Doctor_First, d.Last_Name AS Doctor_Last
FROM Referral r
JOIN Patient p ON r.Patient_ID = p.Patient_ID
JOIN Doctor  d ON r.Doctor_ID  = d.Doctor_ID
ORDER BY r.Status = 'Pending' DESC, r.Referral_Date DESC;


-- Query 3: Visits per doctor, including doctors with zero visits (LEFT JOIN + GROUP BY)
SELECT d.First_Name, d.Last_Name, d.Specialization,
       COUNT(v.Visit_ID) AS Total_Visits
FROM Doctor d
LEFT JOIN Visit v ON d.Doctor_ID = v.Doctor_ID
GROUP BY d.Doctor_ID, d.First_Name, d.Last_Name, d.Specialization
ORDER BY Total_Visits DESC;


-- Query 4: Lab test status counts (Aggregation + GROUP BY)
SELECT Status, COUNT(*) AS Total_Tests
FROM Lab_Test
GROUP BY Status;


-- Query 5: Prescriptions per patient with age (LEFT JOIN + GROUP BY + Function)
SELECT p.Patient_ID, p.First_Name, p.Last_Name,
       GetPatientAge(p.Date_of_Birth) AS Age,
       COUNT(pr.Prescription_ID) AS Total_Prescriptions
FROM Patient p
LEFT JOIN Prescription pr ON p.Patient_ID = pr.Patient_ID
GROUP BY p.Patient_ID, p.First_Name, p.Last_Name, p.Date_of_Birth
ORDER BY Total_Prescriptions DESC;


USE primary_care_db;

INSERT INTO Doctor (First_Name, Last_Name, Specialization, License_Number, Phone, Email) VALUES
('Anna',    'Lindström',  'General Practice',  'LIC-10001', '070-111-2201', 'anna.lindstrom@clinic.se'),
('Erik',    'Bergman',    'Cardiology',         'LIC-10002', '070-222-3302', 'erik.bergman@clinic.se'),
('Sara',    'Johansson',  'Dermatology',        'LIC-10003', '070-333-4403', 'sara.johansson@clinic.se'),
('Marcus',  'Nilsson',    'General Practice',   'LIC-10004', '070-444-5504', 'marcus.nilsson@clinic.se');

INSERT INTO Nurse (First_Name, Last_Name, Shift, Phone, Email) VALUES
('Linda',   'Persson',   'Morning',   '070-555-6601', 'linda.persson@clinic.se'),
('Johan',   'Eriksson',  'Afternoon', '070-666-7702', 'johan.eriksson@clinic.se'),
('Maria',   'Svensson',  'Morning',   '070-777-8803', 'maria.svensson@clinic.se');

INSERT INTO Patient (Personnummer, First_Name, Last_Name, Date_of_Birth, Phone, Email, Address, Emergency_Contact) VALUES
('199003151234', 'Karim',   'Al-Hassan',  '1990-03-15', '073-100-0001', 'karim@email.com',   'Storgatan 1, Stockholm',    'Fatima Al-Hassan: 073-200-0001'),
('198507220987', 'Sofia',   'Larsson',    '1985-07-22', '073-100-0002', 'sofia@email.com',   'Kungsgatan 5, Göteborg',    'Lars Larsson: 073-200-0002'),
('200112041111', 'Mikael',  'Andreasson', '2001-12-04', '073-100-0003', 'mikael@email.com',  'Drottninggatan 8, Malmö',   'Eva Andreasson: 073-200-0003'),
('197801302345', 'Yasmin',  'Holm',       '1978-01-30', '073-100-0004', 'yasmin@email.com',  'Vasagatan 12, Uppsala',     'Ahmad Holm: 073-200-0004'),
('199506175678', 'David',   'Magnusson',  '1995-06-17', '073-100-0005', 'david@email.com',   'Linnégatan 3, Linköping',   'Eva Magnusson: 073-200-0005');

-- Visits (trigger will auto-create journal entries)
INSERT INTO Visit (Visit_Date, Visit_Time, Reason, Status, Patient_ID, Doctor_ID, Nurse_ID) VALUES
('2024-09-10', '09:00:00', 'Annual check-up',                        'Completed', 1, 1, 1),
('2024-09-15', '10:30:00', 'Chest pain and shortness of breath',     'Completed', 2, 2, 2),
('2024-10-01', '08:15:00', 'Skin rash on arms',                      'Completed', 3, 3, 1),
('2024-10-12', '14:00:00', 'High blood pressure follow-up',          'Completed', 4, 1, 3),
('2024-11-05', '11:00:00', 'Fatigue and headache',                   'Completed', 5, 4, 2),
('2024-11-20', '09:45:00', 'Routine blood work review',              'Completed', 1, 4, 1),
('2024-12-01', '13:00:00', 'Joint pain consultation',                'No-show',   2, 2, 3);


UPDATE Journal_Entry SET
    Anamnesis      = 'Patient reports no significant complaints. Blood pressure 120/80 mmHg.',
    Diagnosis      = 'Healthy. Mild vitamin D deficiency.',
    Treatment_Plan = 'Vitamin D supplementation 1000 IU daily for 3 months.',
    Notes          = 'Follow-up in 6 months.'
WHERE Visit_ID = 1;

UPDATE Journal_Entry SET
    Anamnesis      = 'Patient reports chest pain radiating to the left arm and shortness of breath.',
    Diagnosis      = 'Suspected angina pectoris. ECG ordered.',
    Treatment_Plan = 'Nitroglycerine prescribed. Referred to cardiologist for further evaluation.',
    Notes          = 'Patient advised to rest and avoid strenuous activity.'
WHERE Visit_ID = 2;

UPDATE Journal_Entry SET
    Anamnesis      = 'Patient has had a red itchy rash on both forearms for 2 weeks.',
    Diagnosis      = 'Contact dermatitis.',
    Treatment_Plan = 'Hydrocortisone cream 1% applied twice daily for 10 days.',
    Notes          = 'Advised to avoid irritants and wear gloves.'
WHERE Visit_ID = 3;

UPDATE Journal_Entry SET
    Anamnesis      = 'Blood pressure measured at 155/95 mmHg. Patient currently on Amlodipine 5mg.',
    Diagnosis      = 'Hypertension – not adequately controlled.',
    Treatment_Plan = 'Increase Amlodipine to 10mg. Monitor BP weekly.',
    Notes          = 'Lab test ordered for kidney function.'
WHERE Visit_ID = 4;

UPDATE Journal_Entry SET
    Anamnesis      = 'Patient reports persistent fatigue and daily headaches for 3 weeks.',
    Diagnosis      = 'Tension headache. Possible anaemia suspected.',
    Treatment_Plan = 'Blood test ordered. Paracetamol 500mg as needed for headaches.',
    Notes          = 'Return if symptoms worsen.'
WHERE Visit_ID = 5;

UPDATE Journal_Entry SET
    Anamnesis      = 'Routine follow-up. Blood work reviewed with patient.',
    Diagnosis      = 'All values within normal range.',
    Treatment_Plan = 'Continue current medication. No changes required.',
    Notes          = 'Next check-up in 6 months.'
WHERE Visit_ID = 6;

UPDATE Journal_Entry SET
    Anamnesis      = 'Patient did not attend scheduled consultation.',
    Diagnosis      = 'N/A – No-show.',
    Treatment_Plan = 'Reschedule appointment.',
    Notes          = 'Patient contacted by phone after missed visit.'
WHERE Visit_ID = 7;


INSERT INTO Referral (Referral_Date, Referred_To, Reason, Status, Patient_ID, Doctor_ID) VALUES
('2024-09-15', 'Cardiology Dept – Karolinska Hospital', 'Suspected angina pectoris, further cardiac evaluation needed.', 'Accepted',   2, 2),
('2024-10-12', 'Nephrology Dept – Akademiska Hospital', 'Hypertension with possible renal involvement.',                'Pending',    4, 1),
('2024-11-05', 'Haematology Dept – St Görans Hospital', 'Suspected anaemia, further blood panel required.',             'Pending',    5, 4);


INSERT INTO Lab_Test (Test_Name, Test_Date, Result, Status, Patient_ID, Doctor_ID) VALUES
('Complete Blood Count (CBC)',       '2024-09-10', 'All values within normal range.',                  'Completed', 1, 1),
('ECG - Electrocardiogram',          '2024-09-15', 'ST-segment depression in leads II, III, aVF.',    'Completed', 2, 2),
('Renal Function Panel',             '2024-10-12', NULL,                                              'Ordered',   4, 1),
('Full Blood Panel + Iron Studies',  '2024-11-05', NULL,                                              'In Progress', 5, 4),
('Skin Patch Allergy Test',          '2024-10-03', 'Positive reaction to nickel and latex.',          'Completed', 3, 3);



INSERT INTO Prescription (Prescription_Date, Drug_Name, Dosage, Duration, Instructions, Patient_ID, Doctor_ID) VALUES
('2024-09-10', 'Vitamin D3',       '1000 IU',  '3 months',  'Take one tablet daily with food.',             1, 1),
('2024-09-15', 'Nitroglycerine',   '0.5 mg',   'As needed', 'Place under tongue during chest pain episode.', 2, 2),
('2024-10-01', 'Hydrocortisone',   '1% cream', '10 days',   'Apply thin layer to affected area twice daily.',3, 3),
('2024-10-12', 'Amlodipine',       '10 mg',    'Ongoing',   'Take one tablet daily in the morning.',         4, 1),
('2024-11-05', 'Paracetamol',      '500 mg',   'As needed', 'Take 1-2 tablets every 6 hours for headache.',  5, 4);
