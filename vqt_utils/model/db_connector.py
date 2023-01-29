import psycopg2
from vqt_utils.config.config import get_database_config
import logging

class DBConnector:
    config = get_database_config()

    @staticmethod
    def get_connection():
        """This function used to get the database connection object

        Returns:
            connection: psql connection object
        """
        conn = psycopg2.connect(
            database=DBConnector.config['database'],
            user=DBConnector.config['user'],
            password=DBConnector.config['password'],
            host=DBConnector.config['host'],
            port=DBConnector.config['port']
        )
        conn.autocommit = True
        return conn

    @staticmethod
    def execute_query(query, param=None):
        """This function used to excecute a query. It may be SELECT, INSERT, UPDATE or DELETE

        Args:
            query (str): psql query string
            param (tuple, optional): query parameters. Defaults to None.

        Returns:
            list: For SELECT query return the result as list of dict
        """
        try:
            conn = DBConnector.get_connection()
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
            raise e
        finally:
            if conn is not None:
                conn.close()

    @staticmethod
    def fetchall(query, param=None):
        """This function used to run select query

        Args:
            query (str): psql query string
            param (tuple, optional): query parameters. Defaults to None.

        Returns:
            list: Returns the result as list of dict
        """
        try:
            conn = DBConnector.get_connection()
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
    def fetchone(query, param=None):
        """This function used to run select query to fetch single row from db

        Args:
            query (str): psql query string
            param (tuple, optional): query parameters. Defaults to None.

        Returns:
            list: Returns the result as dict
        """
        try:
            conn = DBConnector.get_connection()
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
