"""
The database loan.db consists of 5 tables:
   1. customers - table containing customer data
   2. loans - table containing loan data pertaining to customers
   3. credit - table containing credit and creditscore data pertaining to customers
   4. repayments - table containing loan repayment data pertaining to customers
   5. months - table containing month name and month ID data

You are required to make use of your knowledge in SQL to query the database object (saved as loan.db) and return the requested information.
Simply fill in the vacant space wrapped in triple quotes per question (each function represents a question)

NOTE:
The database will be reset when grading each section. Any changes made to the database in the previous `SQL` section can be ignored.
Each question in this section is isolated unless it is stated that questions are linked.
Remember to clean your data

"""


def question_1():
    """
    Make use of a JOIN to find the `AverageIncome` per `CustomerClass`
    """

    # Using JOIN to combine both credit and customer table where IDs match
    # CustomerClass - credit table
    # Income - customers table
    # CustomerID - credit, customers tables
    # Grouping by CustomerClass to find average income per class
    qry = """
    SELECT (SUM(INCOME) / COUNT(*)) AS AverageIncome, CustomerClass
    FROM customers
    JOIN credit ON customers.CustomerID = credit.CustomerID
    GROUP BY CustomerClass
    """

    return qry


def question_2():
    """
    Make use of a JOIN to return a breakdown of the number of 'RejectedApplications' per 'Province'.
    Ensure consistent use of either the abbreviated or full version of each province, matching the format found in the customer table.
    """

    # Using JOIN to combine both the customer and laon table where IDs match
    # Region - customers table
    # ApprovalStatus - loan table
    # CustomerID - customers, loan tables
    # Need to change each region to accomodate both of them, else return desired region
    qry = """
    SELECT (COUNT(CASE WHEN ApprovalStatus = 'Rejected' THEN 1 ELSE NULL END)) 
    AS RejectedApplications, 
    CASE
        WHEN Region = 'Gauteng' THEN 'GT'
        WHEN Region = 'EasternCape' THEN 'EC'
        WHEN Region = 'Mpumalanga' THEN 'MP'
        WHEN Region = 'WesternCape' THEN 'WC'
        WHEN Region = 'NorthWest' THEN 'NW'
        WHEN Region = 'KwaZulu-Natal' THEN 'KZN'
        WHEN Region = 'Limpopo' THEN 'LP'
        WHEN Region = 'FreeState' THEN 'FS'
        WHEN Region = 'NorthernCape' THEN 'NC'
        ELSE Region
    END AS Province
    FROM customers
    JOIN loans ON customers.CustomerID = loans.CustomerID
    GROUP BY Province
    """

    return qry


def question_3():
    """
    Making use of the `INSERT` function, create a new table called `financing` which will include the following columns:
    `CustomerID`,`Income`,`LoanAmount`,`LoanTerm`,`InterestRate`,`ApprovalStatus` and `CreditScore`

    Do not return the new table, just create it.
    """
    # Using INSERT function to create a new table called financing
    # Income - customers table
    # LoanAmount - loans table
    # LoanTerm - loans table
    # InterestRate - loans table
    # ApprovalStatus - loans table
    # CreditScore - credit table
    # CustomerID - customers, loans, credit tables

    # but the loan dataset may contain multiple loans per id
    # so need to add other tables to the loan dataset

    # NOTE - INSERT function can only be used to insert into a pre-existing table not create a table
    # Table is first created then inserted into
    qry = """
    CREATE TABLE financing (
        CustomerID INT,
        Income DECIMAL(10,2),
        LoanAmount DECIMAL(10,2),
        LoanTerm INT,
        InterestRate DECIMAL(5,2),
        ApprovalStatus VARCHAR(50),
        CreditScore INT
    );
    
    INSERT INTO financing (CustomerID, Income, LoanAmount, LoanTerm, InterestRate, ApprovalStatus, CreditScore)
    SELECT loans.CustomerID, Income, LoanAmount, LoanTerm, InterestRate, ApprovalStatus, CreditScore
    FROM loans
    JOIN customers ON loans.CustomerID = customers.CustomerID
    JOIN credit ON loans.CustomerID = credit.CustomerID
    """

    return qry


# Question 4 and 5 are linked


def question_4():
    """
    Using a `CROSS JOIN` and the `months` table, create a new table called `timeline` that sumarises Repayments per customer per month.
    Columns should be: `CustomerID`, `MonthName`, `NumberOfRepayments`, `AmountTotal`.
    Repayments should only occur between 6am and 6pm London Time.
    Null values to be filled with 0.

    Hint: there should be 12x CustomerID = 1.
    """
    # Create number of Repayments per customer per month
    # CROSS JOIN creates every possible combination between two table - Cartesian Product

    # COALESCE converts NULL values returned from SUM to 0 
    
    # CustomerID - repayments
    # MonthName - months table
    # NumberOfRepayments - count payments in repayments
    # AmountTotal - total amount in repayments
    # MonthID - months table

    # Repayments only occur between 6 am and 6pm London Time
    # Current repayment structure - 2024-01-01T16:22:06.005506
        # 2024 - Year
        # 01-01 - Month and Day
        # T - Time Seperator
        # 16:22:06 - Time (HH:MM:SS)
        # .005506 - Fractional Seconds
    # Account for time zone differences by adding and subtracting time zones from London Time, or GMT/UTC
    # Add 24 to prevent negative numbers, then modulus 24 to find final hour

    qry = """
    CREATE TABLE timeline AS
    SELECT 
        r.CustomerID, 
        m.MonthName, 
        COUNT(CASE 
            WHEN SUBSTRING(r.RepaymentDate, 6, 2) = CASE WHEN m.MonthID < 10 THEN '0' || m.MonthID ELSE CAST(m.MonthID AS TEXT) END
            AND ((CAST(SUBSTRING(r.RepaymentDate, 12, 2) AS INTEGER) + 
                CASE r.TimeZone
                    WHEN 'PST' THEN -8
                    WHEN 'MST' THEN -7
                    WHEN 'PNT' THEN -7
                    WHEN 'CST' THEN -6
                    WHEN 'EST' THEN -5
                    WHEN '-03' THEN -3
                    WHEN 'GMT' THEN 0 
                    WHEN 'UTC' THEN 0
                    WHEN 'CET' THEN 1
                    WHEN 'EET' THEN 2
                    WHEN 'MSK' THEN 3
                    WHEN '+04' THEN 4
                    WHEN 'IST' THEN 5
                    WHEN '+08' THEN 8
                    WHEN 'CST' THEN 8
                    WHEN 'JST' THEN 9
                    WHEN 'AEDT' THEN 11
                    WHEN 'NZDT' THEN 13
                    ELSE 0
                END + 24) % 24) BETWEEN 6 AND 18
            THEN r.Amount 
        END) AS NumberOfRepayments, 
        COALESCE(SUM(CASE 
            WHEN SUBSTRING(r.RepaymentDate, 6, 2) = CASE WHEN m.MonthID < 10 THEN '0' || m.MonthID ELSE CAST(m.MonthID AS TEXT) END
            AND ((CAST(SUBSTRING(r.RepaymentDate, 12, 2) AS INTEGER) + 
                CASE r.TimeZone
                    WHEN 'PST' THEN -8
                    WHEN 'MST' THEN -7
                    WHEN 'PNT' THEN -7
                    WHEN 'CST' THEN -6
                    WHEN 'EST' THEN -5
                    WHEN '-03' THEN -3
                    WHEN 'GMT' THEN 0 
                    WHEN 'UTC' THEN 0
                    WHEN 'CET' THEN 1
                    WHEN 'EET' THEN 2
                    WHEN 'MSK' THEN 3
                    WHEN '+04' THEN 4
                    WHEN 'IST' THEN 5
                    WHEN '+08' THEN 8
                    WHEN 'CST' THEN 8
                    WHEN 'JST' THEN 9
                    WHEN 'AEDT' THEN 11
                    WHEN 'NZDT' THEN 13
                    ELSE 0
                END + 24) % 24) BETWEEN 6 AND 18
            THEN r.Amount 
        END), 0) AS AmountTotal
    FROM repayments AS r
    CROSS JOIN months AS m
    GROUP BY r.CustomerID, m.MonthName
    ORDER BY r.CustomerID
    """

    return qry


def question_5():
    """
    Make use of conditional aggregation to pivot the `timeline` table such that the columns are as follows:
    `CustomerID`, `JanuaryRepayments`, `JanuaryTotal`,...,`DecemberRepayments`, `DecemberTotal`,...etc
    MonthRepayments columns (e.g JanuaryRepayments) should be integers

    Hint: there should be 1x CustomerID = 1
    """

    # Take SUM of each month to find payments and totol for each month per CustomerID
    # Group by CustomerID as well

    qry = """
    SELECT 
        CustomerID,
        SUM(CASE WHEN MonthName = 'January' THEN NumberOfRepayments ELSE 0 END) AS JanuaryRepayments,
        SUM(CASE WHEN MonthName = 'January' THEN AmountTotal ELSE 0 END) AS JanuaryTotal,
        SUM(CASE WHEN MonthName = 'February' THEN NumberOfRepayments ELSE 0 END) AS FebruaryRepayments,
        SUM(CASE WHEN MonthName = 'February' THEN AmountTotal ELSE 0 END) AS FebruaryTotal,
        SUM(CASE WHEN MonthName = 'March' THEN NumberOfRepayments ELSE 0 END) AS MarchRepayments,
        SUM(CASE WHEN MonthName = 'March' THEN AmountTotal ELSE 0 END) AS MarchTotal,
        SUM(CASE WHEN MonthName = 'April' THEN NumberOfRepayments ELSE 0 END) AS AprilRepayments,
        SUM(CASE WHEN MonthName = 'April' THEN AmountTotal ELSE 0 END) AS AprilTotal,
        SUM(CASE WHEN MonthName = 'May' THEN NumberOfRepayments ELSE 0 END) AS MayRepayments,
        SUM(CASE WHEN MonthName = 'May' THEN AmountTotal ELSE 0 END) AS MayTotal,
        SUM(CASE WHEN MonthName = 'June' THEN NumberOfRepayments ELSE 0 END) AS JuneRepayments,
        SUM(CASE WHEN MonthName = 'June' THEN AmountTotal ELSE 0 END) AS JuneTotal,
        SUM(CASE WHEN MonthName = 'July' THEN NumberOfRepayments ELSE 0 END) AS JulyRepayments,
        SUM(CASE WHEN MonthName = 'July' THEN AmountTotal ELSE 0 END) AS JulyTotal,
        SUM(CASE WHEN MonthName = 'August' THEN NumberOfRepayments ELSE 0 END) AS AugustRepayments,
        SUM(CASE WHEN MonthName = 'August' THEN AmountTotal ELSE 0 END) AS AugustTotal,
        SUM(CASE WHEN MonthName = 'September' THEN NumberOfRepayments ELSE 0 END) AS SeptemberRepayments,
        SUM(CASE WHEN MonthName = 'September' THEN AmountTotal ELSE 0 END) AS SeptemberTotal,
        SUM(CASE WHEN MonthName = 'October' THEN NumberOfRepayments ELSE 0 END) AS OctoberRepayments,
        SUM(CASE WHEN MonthName = 'October' THEN AmountTotal ELSE 0 END) AS OctoberTotal,
        SUM(CASE WHEN MonthName = 'November' THEN NumberOfRepayments ELSE 0 END) AS NovemberRepayments,
        SUM(CASE WHEN MonthName = 'November' THEN AmountTotal ELSE 0 END) AS NovemberTotal,
        SUM(CASE WHEN MonthName = 'December' THEN NumberOfRepayments ELSE 0 END) AS DecemberRepayments,
        SUM(CASE WHEN MonthName = 'December' THEN AmountTotal ELSE 0 END) AS DecemberTotal
    FROM timeline
    GROUP BY CustomerID
    
    """

    return qry


# QUESTION 6 and 7 are linked, Do not be concerned with timezones or repayment times for these question.


def question_6():
    """
    The `customers` table was created by merging two separate tables: one containing data for male customers and the other for female customers.
    Due to an error, the data in the age columns were misaligned in both original tables, resulting in a shift of two places upwards in
    relation to the corresponding CustomerID.

    Create a table called `corrected_customers` with columns: `CustomerID`, `Age`, `CorrectedAge`, `Gender`
    Utilize a window function to correct this mistake in the new `CorrectedAge` column.
    Null values can be input manually - i.e. values that overflow should loop to the top of each gender.

    Also return a result set for this table (ie SELECT * FROM corrected_customers)
    """

    # need to shift the age two places downward
    # data was misaligned in both tables, meaning that ages for each gender must be shifted seperately
        # age within males shifted two places downward
        # age within females shifted two places downward
    # updating the first two males and females manually
    # first two woman - ID 1 and ID 2 
    # first two men - ID 7 and ID 8

    # then add an additional SELECT command using a semi-colon to display the same table

    qry = """
    CREATE TABLE corrected_customers (
        CustomerID INT,
        Age INT,
        CorrectedAge INT,
        Gender VARCHAR(10)
    );
    
    INSERT INTO corrected_customers (CustomerID, Age, CorrectedAge, Gender)
    SELECT 
        CustomerID, 
        Age,
        LAG(Age, 2) OVER (PARTITION BY Gender ORDER BY CustomerID) AS CorrectedAge,
        Gender
    FROM customers;
    
    UPDATE corrected_customers
    SET CorrectedAge = 52
    WHERE CustomerID = 1;
    
    UPDATE corrected_customers
    SET CorrectedAge = 71
    WHERE CustomerID = 2;

    UPDATE corrected_customers
    SET CorrectedAge = 39
    WHERE CustomerID = 7;
    
    UPDATE corrected_customers
    SET CorrectedAge = 51
    WHERE CustomerID = 8;
    
    SELECT * FROM corrected_customers;
    """

    return qry


def question_7():
    """
    Create a column in corrected_customers called 'AgeCategory' that categorizes customers by age.
    Age categories should be as follows:
        - `Teen`: CorrectedAge < 20
        - `Young Adult`: 20 <= CorrectedAge < 30
        - `Adult`: 30 <= CorrectedAge < 60
        - `Pensioner`: CorrectedAge >= 60

    Make use of a windows function to assign a rank to each customer based on the total number of repayments per age group. Add this into a "Rank" column.
    The ranking should not skip numbers in the sequence, even when there are ties, i.e. 1,2,2,2,3,4 not 1,2,2,2,5,6
    Customers with no repayments should be included as 0 in the result.

    Return columns: `CustomerID`, `Age`, `CorrectedAge`, `Gender`, `AgeCategory`, `Rank`
    """

    # first filter the CorrectedAge to find the AgeCategory

    # Need to use DENSE_RANK() to not skip numbers in the sequence, even when there are ties
    # Need to first count how many repayments per customer in order to rank them per age group
    # Join the repayments table to the customers table and match by CustomerID

    qry = """
    SELECT 
        cc.CustomerID, 
        cc.Age, 
        cc.CorrectedAge, 
        cc.Gender, 
        CASE 
            WHEN cc.CorrectedAge < 20 THEN 'Teen'
            WHEN cc.CorrectedAge >= 20 AND cc.CorrectedAge < 30 THEN 'Young Adult'
            WHEN cc.CorrectedAge >= 30 AND cc.CorrectedAge < 60 THEN 'Adult'
            WHEN cc.CorrectedAge >= 60 THEN 'Pensioner'
            ELSE NULL
        END AS AgeCategory,
        DENSE_RANK() OVER (PARTITION BY 
            CASE 
                WHEN cc.CorrectedAge < 20 THEN 'Teen'
                WHEN cc.CorrectedAge >= 20 AND cc.CorrectedAge < 30 THEN 'Young Adult'
                WHEN cc.CorrectedAge >= 30 AND cc.CorrectedAge < 60 THEN 'Adult'
                WHEN cc.CorrectedAge >= 60 THEN 'Pensioner'
            END 
            ORDER BY COALESCE(COUNT(r.Amount), 0) DESC
        ) AS Rank
    FROM corrected_customers cc
    LEFT JOIN repayments r ON r.CustomerID = cc.CustomerID
    GROUP BY cc.CustomerID, cc.Age, cc.CorrectedAge, cc.Gender
    ORDER BY Rank ASC;
    """

    return qry
