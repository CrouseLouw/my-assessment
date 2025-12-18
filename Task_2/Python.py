import os

import numpy as np
import pandas as pd

"""
To answer the following questions, make use of datasets: 
    'scheduled_loan_repayments.csv'
    'actual_loan_repayments.csv'
These files are located in the 'data' folder. 

'scheduled_loan_repayments.csv' contains the expected monthly payments for each loan. These values are constant regardless of what is actually paid.
'actual_loan_repayments.csv' contains the actual amount paid to each loan for each month.

All loans have a loan term of 2 years with an annual interest rate of 10%. Repayments are scheduled monthly.
A type 1 default occurs on a loan when any scheduled monthly repayment is not met in full.
A type 2 default occurs on a loan when more than 15% of the expected total payments are unpaid for the year.

Note: Do not round any final answers.

"""


def calculate_df_balances(df_scheduled, df_actual):
    """
    This is a utility function that creates a merged dataframe that will be used in the following questions.
    This function will not be graded, do not make changes to it.

    Args:
        df_scheduled (DataFrame): Dataframe created from the 'scheduled_loan_repayments.csv' dataset
        df_actual (DataFrame): Dataframe created from the 'actual_loan_repayments.csv' dataset

    Returns:
        DataFrame: A merged Dataframe with additional calculated columns to help with the following questions.

    """

    df_merged = pd.merge(df_actual, df_scheduled)

    def calculate_balance(group):
        r_monthly = 0.1 / 12
        group = group.sort_values("Month")
        balances = []
        interest_payments = []
        loan_start_balances = []
        for index, row in group.iterrows():
            if balances:
                interest_payment = balances[-1] * r_monthly
                balance_with_interest = balances[-1] + interest_payment
            else:
                interest_payment = row["LoanAmount"] * r_monthly
                balance_with_interest = row["LoanAmount"] + interest_payment
                loan_start_balances.append(row["LoanAmount"])

            new_balance = balance_with_interest - row["ActualRepayment"]
            interest_payments.append(interest_payment)

            new_balance = max(0, new_balance)
            balances.append(new_balance)

        loan_start_balances.extend(balances)
        loan_start_balances.pop()
        group["LoanBalanceStart"] = loan_start_balances
        group["LoanBalanceEnd"] = balances
        group["InterestPayment"] = interest_payments
        return group

    df_balances = (
        df_merged.groupby("LoanID", as_index=False)
        .apply(calculate_balance)
        .reset_index(drop=True)
    )

    df_balances["LoanBalanceEnd"] = df_balances["LoanBalanceEnd"].round(2)
    df_balances["InterestPayment"] = df_balances["InterestPayment"].round(2)
    df_balances["LoanBalanceStart"] = df_balances["LoanBalanceStart"].round(2)

    return df_balances


# Do not edit these directories
root = os.getcwd()

if "Task_2" in root:
    df_scheduled = pd.read_csv("data/scheduled_loan_repayments.csv")
    df_actual = pd.read_csv("data/actual_loan_repayments.csv")
else:
    df_scheduled = pd.read_csv("Task_2/data/scheduled_loan_repayments.csv")
    df_actual = pd.read_csv("Task_2/data/actual_loan_repayments.csv")

df_balances = calculate_df_balances(df_scheduled, df_actual)


def question_1(df_balances):
    """
    Calculate the percent of loans that defaulted as per the type 1 default definition.

    Args:
        df_balances (DataFrame): Dataframe created from the 'calculate_df_balances()' function

    Returns:
        float: The percentage of type 1 defaulted loans (ie 50.0 not 0.5)

    """

    # Create two arrays
    # arr_TotalLoans counts total amount of LoanIDs
    # arr_Type1Loans counts total amount of Type1 Loans

    arr_TotalLoans = []
    arr_Type1Loans = []

    # Loop through df_balances table to fill arrays
    for loan, actual, scheduled in zip(df_balances['LoanID'], df_balances['ActualRepayment'], df_balances['ScheduledRepayment']):
        if loan not in arr_TotalLoans:  # tallying total amount of loans by id
            arr_TotalLoans.append(loan)
        if actual < scheduled:  # Type1 condition met
            if loan not in arr_Type1Loans:
                arr_Type1Loans.append(loan)

    # Finding final percentage (float)
    default_rate_percent = (len(arr_Type1Loans) * 1.0) / (len(arr_TotalLoans) * 1.0) * 100
    return default_rate_percent

def question_2(df_scheduled, df_balances):
    """
    Calculate the percent of loans that defaulted as per the type 2 default definition

    Args:
        df_balances (DataFrame): Dataframe created from the 'calculate_df_balances()' function
        df_scheduled (DataFrame): Dataframe created from the 'scheduled_loan_repayments.csv' dataset

    Returns:
        float: The percentage of type 2 defaulted loans (ie 50.0 not 0.5)

    """

    # Create dictionary of every loans
    dic_loans = {}

    # Count amount of type 2 defaulted loans
    Type2_count = 0

    # Loop through df_balances table to fill arrays
    for loan, actual, scheduled in zip(df_balances["LoanID"], df_balances["ActualRepayment"], df_balances["ScheduledRepayment"]):
        # tally up until the 12 months
        if loan not in dic_loans:  # add new record
            end_of_year = 12*scheduled
            dic_loans[loan] = [actual, end_of_year]  # [total_actual, total_scheduled]
        else:
            dic_loans[loan][0] += actual

    # Check each loan for Type 2 default
    for loan in dic_loans:
        total_actual = dic_loans[loan][0]
        total_scheduled = dic_loans[loan][1]
        unpaid = total_scheduled - total_actual
        if unpaid > 0.15 * total_scheduled:  # More than 15% unpaid
            Type2_count += 1
    
    default_rate_percent = (Type2_count * 100.0) / len(dic_loans)
    
    return default_rate_percent


def question_3(df_balances):
    """
    Calculate the anualized portfolio CPR (As a %) from the geometric mean SMM.
    SMM is calculated as: (Unscheduled Principal)/(Start of Month Loan Balance)
    SMM_mean is calculated as (∏(1+SMM))^(1/12) - 1
    CPR is calculated as: 1 - (1- SMM_mean)^12

    Args:
        df_balances (DataFrame): Dataframe created from the 'calculate_df_balances()' function

    Returns:
        float: The anualized CPR of the loan portfolio as a percent.

    """

    # unsceduled principle - extra principle payment a borrower makes beyound the fixed amount
    # note, the geometric mean SMM needs to be calculated, therefore it must first be grouped by month, 
    # then calculate the SMM for each month, then take the geometric mean across months
    
    # Group by month and calculate monthly totals
    monthly_groups = df_balances.groupby('Month')  # Replace 'Month' with your actual month column name
    
    # calculate product of (1 + SMM) across months
    product = 1.0
    
    for month, group in monthly_groups:
        monthly_unscheduled = 0
        monthly_start_balance = 0
        
        # Sum up unscheduled principal and starting balances for this month
        for loan, actual, scheduled, start in zip(group["LoanID"], group["ActualRepayment"], group["ScheduledRepayment"], group["LoanBalanceStart"]):
            # UnsceduledPrinciple = (ActualRepayment - SceduledRepayment)
            # take max between 0 and UnsceduledPrinciple to only get positive number
            unsceduled_principle = max(0, actual - scheduled)
            monthly_unscheduled += unsceduled_principle
            monthly_start_balance += start
        
        # Calculate SMM for this month
        SMM = monthly_unscheduled / monthly_start_balance
        product *= (1 + SMM)
    
    # calculate SMM_mean 
    SMM_mean = product ** (1.0 / 12.0) - 1
    # calculate CPR
    CPR = 1 - (1 - SMM_mean) ** 12
    # calculate CPR percentage
    cpr_percent = CPR * 100
    return cpr_percent


def question_4(df_balances):
    """
    Calculate the predicted total loss for the second year in the loan term.
    Use the equation: probability_of_default * total_loan_balance * (1 - recovery_rate).
    The probability_of_default value must be taken from either your question_1 or question_2 answer.
    Decide between the two answers based on which default definition you believe to be the more useful metric.
    Assume a recovery rate of 80%

    Args:
        df_balances (DataFrame): Dataframe created from the 'calculate_df_balances()' function

    Returns:
        float: The predicted total loss for the second year in the loan term.

    """

    # probability_of_default - probability a borrower won't repay their debt in one year
    # Type2 default probability better suited - analyses payments over one year as a whole in which previous missed full payments can be caught up
    # One payment can be missed trigerring a Type1 default, but user could still catch up payments so that less 15% of the expected total payments are unpaid for the year

    # probability_of_default
    probability_of_default = question_2(df_scheduled, df_balances) / 100.0

    # sum of all loan balances
    total_loan_balance = 0.0
    # Create dictionary of every loan
    dic_loans = {}

    # iterate through all the end balances, updating for each index as the months go on
    # allows end balances for all loans to be found, even if payments in the last months are missed by some chance
    
    for loan, end_balance in zip(df_balances["LoanID"], df_balances["LoanBalanceEnd"]):
        # Update end balance for loan id
        dic_loans[loan] = end_balance

    # sum through loan dictionary
    for loan in dic_loans:
        total_loan_balance += dic_loans[loan]

    # recovery rate
    recovery_rate = 0.80

    # total loss calculation
    total_loss = probability_of_default * total_loan_balance * (1 - recovery_rate)
        
    return total_loss
