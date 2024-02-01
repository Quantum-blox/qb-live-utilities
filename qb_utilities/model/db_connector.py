import os
import psycopg2
from qb_utilities.config.config import DatabaseConfig
from qb_utilities.config.config import TickDatabaseConfig

from qb_utilities.logger.logger import logging

class DBConnector:
    @staticmethod
    def get_connection(config=DatabaseConfig):
        """This function used to get the database connection object

        Args:
            config (class): Database configuration class

        Returns:
            connection: psql connection object
        """
        db_config = {
            'database': config.DB_NAME,
            'user': config.USER,
            'password': config.PASSWORD,
            'host': config.HOST,
            'port': config.PORT
        }

        conn = psycopg2.connect(**db_config)
        conn.autocommit = True
        return conn

    @staticmethod
    def execute_query(query, param=None, config=DatabaseConfig):
        """This function used to execute a query.

        Args:
            query (str): psql query string
            param (tuple, optional): query parameters. Defaults to None.
            config (class): Database configuration class

        Returns:
            list: For SELECT query, return the result as a list of dict
        """
        try:
            conn = DBConnector.get_connection(config)
            cursor = conn.cursor()
            cursor.execute(query, param)
            if cursor.description is None:
                return
            records = cursor.fetchall()
            column_names = [column[0] for column in cursor.description]
            insert_object = []
            for record in records:
                insert_object.append(dict(zip(column_names, record)))
            conn.commit()
            conn.close()
            return insert_object
        except psycopg2.Error as e:
            logging.exception(e)
            raise e
        finally:
            if conn is not None:
                conn.close()

    @staticmethod
    def fetchall(query, param=None,config=DatabaseConfig):
        """This function used to run select query

        Args:
            query (str): psql query string
            param (tuple, optional): query parameters. Defaults to None.

        Returns:
            list: Returns the result as list of dict
        """
        try:
            conn = DBConnector.get_connection(config)
            cursor = conn.cursor()
            cursor.execute(query, param)
            # cursor.description will be none for insert, update and delete
            if cursor.description is None:
                return
            records = cursor.fetchall()
            column_names = [column[0] for column in cursor.description]
            insert_object = []
            for record in records:
                insert_object.append(dict(zip(column_names, record)))
            conn.commit()
            conn.close()
            return insert_object

        except psycopg2.Error as e:
            logging.exception(e)
        finally:
            if conn is not None:
                conn.close()

    @staticmethod
    def fetchone(query, param=None,config=DatabaseConfig):
        """This function used to run select query to fetch single row from db

        Args:
            query (str): psql query string
            param (tuple, optional): query parameters. Defaults to None.

        Returns:
            list: Returns the result as dict
        """
        try:
            conn = DBConnector.get_connection(config)
            cursor = conn.cursor()
            cursor.execute(query, param)
            # cursor.description will be none for insert, update and delete
            if cursor.description is None:
                return
            records = cursor.fetchone()
            if records == None:
                return None

            column_names = [column[0] for column in cursor.description]
            
            conn.commit()
            conn.close()
            return dict(zip(column_names, records))

        except psycopg2.Error as e:
            logging.exception(e)
        finally:
            if conn is not None:
                conn.close()
