# import re

# import pandas as pd


# class PIIDetector:

#     PII_COLUMN_NAMES = {
#         "name",
#         "email",
#         "phone",
#         "mobile",
#         "address",
#         "aadhaar",
#         "ssn"
#     }

#     EMAIL_PATTERN = re.compile(
#         r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
#     )

#     PHONE_PATTERN = re.compile(
#         r"^\d{10}$"
#     )

#     AADHAAR_PATTERN = re.compile(
#         r"^\d{12}$"
#     )

#     def detect_pii_columns(
#         self,
#         df: pd.DataFrame
#     ) -> list[str]:

#         detected = []

#         for column in df.columns:

#             column_lower = column.lower()

#             if column_lower in self.PII_COLUMN_NAMES:
#                 detected.append(column)

#         return detected

#     def detect_pii_by_values(
#         self,
#         df: pd.DataFrame
#     ) -> list[str]:

#         detected = []

#         for column in df.columns:

#             sample_values = (
#                 df[column]
#                 .dropna()
#                 .astype(str)
#                 .head(20)
#             )

#             for value in sample_values:

#                 if self.EMAIL_PATTERN.match(value):
#                     detected.append(column)
#                     break

#                 if self.PHONE_PATTERN.match(value):
#                     detected.append(column)
#                     break

#                 if self.AADHAAR_PATTERN.match(value):
#                     detected.append(column)
#                     break

#         return detected

#     def find_pii_columns(
#         self,
#         df: pd.DataFrame
#     ) -> list[str]:

#         by_name = self.detect_pii_columns(df)

#         by_value = self.detect_pii_by_values(df)

#         return list(
#             set(by_name + by_value)
#         )

#     def sanitize_dataframe(
#         self,
#         df: pd.DataFrame
#     ):

#         pii_columns = self.find_pii_columns(df)

#         sanitized_df = df.copy()

#         for column in pii_columns:
#             sanitized_df[column] = "MASKED"

#         return sanitized_df, pii_columns

import re
from collections import defaultdict

import pandas as pd


class PIIDetector:
    """
    Enterprise-grade PII detector using column names and value patterns.
    """

    COLUMN_KEYWORDS = {
        "PERSON": {
            "name",
            "firstname",
            "lastname",
            "fullname",
            "customer_name",
            "employee_name",
            "username",
        },
        "CONTACT": {
            "email",
            "mail",
            "phone",
            "mobile",
            "contact",
            "fax",
        },
        "ADDRESS": {
            "address",
            "street",
            "city",
            "zipcode",
            "postal",
            "pincode",
            "location",
        },
        "GOVERNMENT": {
            "aadhaar",
            "pan",
            "passport",
            "ssn",
            "license",
            "voter",
        },
        "FINANCIAL": {
            "account",
            "bank",
            "ifsc",
            "iban",
            "swift",
            "credit_card",
            "debit_card",
            "upi",
        },
        "EMPLOYEE": {
            "employee_id",
            "emp_id",
            "staff_id",
            "payroll_id",
        },
        "HEALTH": {
            "medical",
            "insurance",
            "diagnosis",
            "prescription",
        },
        "DIGITAL": {
            "ip",
            "ipv4",
            "ipv6",
            "mac",
            "imei",
            "device_id",
        },
    }

    PATTERNS = {
        "EMAIL": re.compile(
            r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
        ),

        "PHONE": re.compile(
            r"^(?:\+91[- ]?)?[6-9]\d{9}$"
        ),

        "AADHAAR": re.compile(
            r"^\d{4}\s?\d{4}\s?\d{4}$"
        ),

        "PAN": re.compile(
            r"^[A-Z]{5}[0-9]{4}[A-Z]$"
        ),

        "PASSPORT": re.compile(
            r"^[A-PR-WYa-pr-wy][1-9]\d{6}$"
        ),

        "IFSC": re.compile(
            r"^[A-Z]{4}0[A-Z0-9]{6}$"
        ),

        "IPV4": re.compile(
            r"^(?:\d{1,3}\.){3}\d{1,3}$"
        ),

        "MAC": re.compile(
            r"^(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$"
        ),

        "UUID": re.compile(
            r"^[0-9a-fA-F]{8}-"
            r"[0-9a-fA-F]{4}-"
            r"[0-9a-fA-F]{4}-"
            r"[0-9a-fA-F]{4}-"
            r"[0-9a-fA-F]{12}$"
        ),

        "CREDIT_CARD": re.compile(
            r"^(?:\d[ -]*?){13,19}$"
        ),
    }

    SAMPLE_SIZE = 100

    def detect_columns_by_name(self, df):
        result = defaultdict(list)

        for col in df.columns:

            lower = col.lower()

            for category, keywords in self.COLUMN_KEYWORDS.items():

                if any(keyword in lower for keyword in keywords):
                    result[col].append(category)

        return result

    def detect_columns_by_values(self, df):

        result = defaultdict(list)

        for column in df.columns:

            values = (
                df[column]
                .dropna()
                .astype(str)
                .head(self.SAMPLE_SIZE)
            )

            for value in values:

                value = value.strip()

                for pii_type, pattern in self.PATTERNS.items():

                    if pattern.fullmatch(value):
                        result[column].append(pii_type)
                        break

        return result

    def find_pii_columns(self, df):

        name_result = self.detect_columns_by_name(df)
        value_result = self.detect_columns_by_values(df)

        report = {}

        for column in df.columns:

            categories = list(
                set(name_result.get(column, []))
            )

            entities = list(
                set(value_result.get(column, []))
            )

            if categories or entities:

                report[column] = {
                    "categories": categories,
                    "entities": entities,
                    "confidence":
                        "HIGH"
                        if categories and entities
                        else "MEDIUM"
                }

        return report

    def sanitize_dataframe(self, df):

        report = self.find_pii_columns(df)

        copy = df.copy()

        for column in report:
            copy[column] = "MASKED"

        return copy, report