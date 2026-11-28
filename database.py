
import os
import base64
import pymysql
from flask import current_app, g


class MySQL:
    def init_app(self, app):
        ca_b64 = os.getenv("MYSQL_SSL_CA_B64")

        if ca_b64:
            ca_path = "/tmp/aiven-ca.pem"

            with open(ca_path, "wb") as ca_file:
                ca_file.write(base64.b64decode(ca_b64))

            app.config["MYSQL_CUSTOM_OPTIONS"] = {
                "ssl": {"ca": ca_path}
            }

        app.teardown_appcontext(self.close_connection)

    @property
    def connection(self):
        if "mysql_connection" not in g:
            config = current_app.config

            options = config.get("MYSQL_CUSTOM_OPTIONS", {}).copy()

            g.mysql_connection = pymysql.connect(
                host=config["MYSQL_HOST"],
                port=int(config.get("MYSQL_PORT", 3306)),
                user=config["MYSQL_USER"],
                password=config["MYSQL_PASSWORD"],
                database=config["MYSQL_DB"],
                cursorclass=pymysql.cursors.Cursor,
                **options
            )

        return g.mysql_connection

    def close_connection(self, exception=None):
        connection = g.pop("mysql_connection", None)
        if connection is not None:
            connection.close()


mysql = MySQL()
