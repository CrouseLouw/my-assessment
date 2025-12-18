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
Each question in this section is isolated, for example, you do not need to consider how Q5 may affect Q4.
Remember to clean your data.

"""


def question_1():
    """
    Find the name, surname and customer ids for all the duplicated customer ids in the customers dataset.
    Return the `Name`, `Surname` and `CustomerID`
    """
    
    # GROUP BY and HAVING used for finding duplicated ids
    # find ids with total number of same CustomerIDs more than 1
    qry = """
    SELECT Name, Surname, CustomerID
    FROM customers
    GROUP BY Name, Surname, CustomerID
    HAVING COUNT(CustomerID) > 1
    """

    return qry


def question_2():
    """
    Return the `Name`, `Surname` and `Income` of all female customers in the dataset in descending order of income
    """

    # use ORDER BY _ DESC to sort Incomes where Gender is Female
    qry = """
    SELECT Name, Surname, Income
    FROM customers
    WHERE Gender = 'Female'
    ORDER BY Income DESC
    """

    return qry


def question_3():
    """
    Calculate the percentage of approved loans by LoanTerm, with the result displayed as a percentage out of 100.
    ie 50 not 0.5
    There is only 1 loan per customer ID.
    """

    # Using COUNT and CASE WHEN the status is 'Approved' to tally total approved 
    # then save as PercentageApproved over total entries
    qry = """  
    SELECT 
        (COUNT(CASE WHEN ApprovalStatus = 'Approved' THEN 1 ELSE NULL END) * 100.0 / COUNT(*)) AS PercentageApproved
    FROM loans
    WHERE ApprovalStatus IN ('Approved', 'Rejected')
    """

    return qry


def question_4():
    """
    Return a breakdown of the number of customers per CustomerClass in the credit data
    Return columns `CustomerClass` and `Count`
    """

    # Using GROUP BY to then COUNT values within a grouped 
    qry = """
    SELECT CustomerClass, COUNT(*) AS Count
    FROM credit
    GROUP BY CustomerClass
    """

    return qry


def question_5():
    """
    Make use of the UPDATE function to amend/fix the following: Customers with a CreditScore between and including 600 to 650 must be classified as CustomerClass C.
    """

    # Using UPDATE and SET to update values in credit table WHERE CreditScore is
    # between 600 and 650 inclusive
    qry = """
    UPDATE credit
    SET CustomerClass = 'C'
    WHERE CreditScore >= 600 AND CreditScore <= 650
    """

    return qry
