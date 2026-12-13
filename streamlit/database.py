import streamlit as st
import mysql.connector
from mysql.connector import Error


def get_connection():
    """
    Create a connection to the Cart2Insights MySQL database.
    """

    try:
        config = st.secrets["mysql"]

        connection = mysql.connector.connect(
            host=config["host"],
            port=int(config["port"]),
            user=config["user"],
            password=config["password"],
            database=config["database"]
        )

        return connection

    except KeyError as error:
        raise RuntimeError(
            "MySQL configuration missing in .streamlit/secrets.toml"
        ) from error

    except Error as error:
        raise ConnectionError(
            f"MySQL connection failed: {error}"
        ) from error


def test_connection():
    """
    Verify MySQL connection and database availability.
    """

    connection = None
    cursor = None

    try:
        connection = get_connection()

        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE(), VERSION()")

        result = cursor.fetchone()

        return result

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
