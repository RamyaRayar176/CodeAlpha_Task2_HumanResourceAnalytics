import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

def generate_hr_data(num_employees=1000):
    # Removed Faker dependency to ensure it runs without install delays
    random.seed(42)
    np.random.seed(42)

    data = []
    
    first_names = ['James', 'Mary', 'John', 'Patricia', 'Robert', 'Jennifer', 'Michael', 'Linda', 'William', 'Elizabeth',
                   'David', 'Barbara', 'Richard', 'Susan', 'Joseph', 'Jessica', 'Thomas', 'Sarah', 'Charles', 'Karen']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez']
    
    departments = ['Sales', 'Engineering', 'HR', 'Marketing', 'Finance', 'Operations']
    roles = {
        'Sales': ['Sales Representative', 'Sales Manager', 'Account Executive'],
        'Engineering': ['Software Engineer', 'DevOps Engineer', 'Data Scientist', 'Engineering Manager'],
        'HR': ['HR Specialist', 'Recruiter', 'HR Manager'],
        'Marketing': ['Marketing Coordinator', 'Content Strategist', 'Marketing Manager'],
        'Finance': ['Accountant', 'Financial Analyst', 'Finance Manager'],
        'Operations': ['Operations Analyst', 'Operations Manager']
    }
    recruitment_sources = ['LinkedIn', 'Indeed', 'Referral', 'Career Fair', 'Website']
    
    start_date = datetime(2020, 1, 1)
    end_date = datetime(2025, 12, 31)
    
    def random_date(start, end):
        delta = end - start
        int_delta = (delta.days * 24 * 60 * 60) + delta.seconds
        random_second = random.randrange(int_delta)
        return start + timedelta(seconds=random_second)

    for i in range(num_employees):
        # Basic Info
        emp_id = f'EMP-{10000+i}'
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        gender = random.choice(['Male', 'Female'])
        dept = random.choice(departments)
        role = random.choice(roles[dept])
        
        # Hiring Info
        date_joined = random_date(start_date, end_date)
        recruitment_source = random.choice(recruitment_sources)
        
        # Salary based on department and role level (simplified)
        base_salary = 50000
        if 'Manager' in role:
            base_salary += 40000
        if dept in ['Engineering', 'Finance']:
            base_salary += 20000
            
        salary = int(np.random.normal(base_salary, 5000))
        
        # Performance & Satisfaction (1-5)
        performance_score = random.choices([1, 2, 3, 4, 5], weights=[0.05, 0.1, 0.5, 0.25, 0.1])[0]
        satisfaction_score = random.choices([1, 2, 3, 4, 5], weights=[0.05, 0.1, 0.2, 0.4, 0.25])[0]
        
        # Attrition Logic
        yrs_service = (datetime.now() - date_joined).days / 365.25
        
        attrition = 'No'
        date_left = None
        
        # Probability of leaving
        prob_leave = 0.1
        if satisfaction_score <= 2: prob_leave += 0.3
        if performance_score <= 2: prob_leave += 0.2
        if yrs_service > 2: prob_leave += 0.1
             
        if random.random() < prob_leave and date_joined.date() < datetime.now().date():
            attrition = 'Yes'
            # Left sometime after joining
            max_days = (datetime.now() - date_joined).days
            if max_days > 30:
                days_stayed = random.randint(30, max_days)
                date_left = date_joined + timedelta(days=days_stayed)
            else:
                 attrition = 'No' # Too new to leave
            
        data.append({
            'EmployeeID': emp_id,
            'Name': name,
            'Gender': gender,
            'Department': dept,
            'Role': role,
            'DateJoined': date_joined.date(),
            'DateLeft': date_left.date() if date_left else None,
            'Attrition': attrition,
            'Salary': salary,
            'PerformanceScore': performance_score,
            'SatisfactionScore': satisfaction_score,
            'RecruitmentSource': recruitment_source,
            'WorkLifeBalance': random.randint(1, 4),
            'TrainingTimesLastYear': random.randint(0, 6)
        })

    df = pd.DataFrame(data)
    return df

if __name__ == "__main__":
    print("Generating synthetic HR data (no faker)...")
    df = generate_hr_data(1500)
    output_key = 'hr_data.csv'
    df.to_csv(output_key, index=False)
    print(f"Data generated and saved to {output_key}")
    print(df.head())
