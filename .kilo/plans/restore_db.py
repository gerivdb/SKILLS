import sqlite3
c = sqlite3.connect(r'D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax_sot.db')
c.execute("UPDATE citizens SET path = 'citizens/kilo-config-guardian/' WHERE id = 'KILO_CONFIG_GUARDIAN'")
c.commit()
print('Base restaurée : KILO_CONFIG_GUARDIAN path rétabli')
c.close()
