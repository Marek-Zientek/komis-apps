import pymysql

# Oszukujemy Django, że mamy nowszą wersję klienta bazy
pymysql.version_info = (2, 2, 1, 'final', 0)
pymysql.install_as_MySQLdb()
