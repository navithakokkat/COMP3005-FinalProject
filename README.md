# COMP3005 Final Project: Health and Fitness Club Management System 

A Python application for managing health and fitness club operations in PostgreSQL.

### Setup Requirements

- **Python 3.7+**
- **PostgreSQL** installed locally
- **pgAdmin** installed and running
- **psycopg2** Python library

### Database Setup

1. Clone this repository.
2. In pgAdmin, create a new database called `HealthAndFitnessClubDB`
3. Right-click on the database and open **Query Tool**
4. Execute the `DDL.sql` file to create all tables, views, triggers, and indexes
5. Execute the `DML.sql` file to populate the database with sample data

### Configuration

Before running, update your database credentials in `Application.py`:

```python
DB_NAME = "HealthAndFitnessClubDB"
DB_USER = "your_username" 
DB_PASSWORD = "your_password"
DB_HOST = "localhost"
DB_PORT = "5432"
```

### Running the Application

Run from the project's app directory:

```python
python Application.py
```

### Video Demonstration

Link to video demo: https://youtu.be/ZVTGYvRSGnI