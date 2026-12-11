import sqlite3
c = sqlite3.connect(r'D:\DO\WEB\TOOLS\L4-TOOLS\SKILLS\.kilo\plans\dax_sot.db')
c.execute("UPDATE citizens SET path = 'D:\\DO\\WEB\\TOOLS\\SKILLS' WHERE id = 'KILO_CONFIG_GUARDIAN'")
c.commit()
print('Modification appliquée : KILO_CONFIG_GUARDIAN path changé')
c.close()
