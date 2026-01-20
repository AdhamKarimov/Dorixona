import psycopg2
from prettytable import PrettyTable
conn = psycopg2.connect(
    dbname="apteka",
    user="postgres",
    password="123",
    host="localhost",
    port="5432"
)
cur = conn.cursor()
sql1 = '''
select * from dorilar
'''

s2 = '''
CREATE TABLE IF NOT EXISTS dorilar (
    id SERIAL PRIMARY KEY,
    nomi VARCHAR(100) NOT NULL,
    make VARCHAR(20),
    miqdori int,
    narxi decimal(12,2),
    muddati date
);

'''
cur.execute(s2)
s3='''
create table if not exists xodimlar (
    id SERIAL PRIMARY KEY,
    ismi VARCHAR(100),
    familyasi varchar(100),
    lavozimi varchar(100),
    telefoni varchar(24),
    maoshi decimal(12,2)
);

'''

cur.execute(s3)
s4='''
create table if not exists sotuv (
    id SERIAL PRIMARY KEY,
    dori_id int references dorilar(id),
    xodim_id int references xodimlar(id),
    miqdor int  not null,
    jami_narxi  decimal(12,2),
    sana timestamp default 
    current_timestamp
);
    
'''
cur.execute(s4)
conn.commit()
# Malumot qo‘shish

def xodim_qosh():
    ismi=input("ismi:")
    familyasi=input("familia:")
    lavozimi=input("lavozimi:")
    telefoni=input("telefoni:")
    maoshi=float(input("maoshi:"))
    try:
        cur.execute("""insert into xodimlar (ismi,familyasi,lavozimi,telefoni,maoshi) values (%s,%s,%s,%s,%s)""",
                    (ismi,familyasi,lavozimi,telefoni,maoshi))
        conn.commit()
        print("xodim muvofaqqiyatli qoshildi!")
    except:
        conn.rollback()
        print("xato")

def dori_qosh():
    nomi=input("dori nomini kiriting:")
    make=input("make nomini kiriting:")
    miqdori = int(input("miqdori:"))
    narxi=float(input("narxi:"))
    muddati=input("sana:")
    if muddati == "":
        muddati=None
    try:
        cur.execute("""select * from dorilar where nomi = %s and make = %s and narxi=%s""",
                    (nomi,make,narxi))
        s=cur.fetchall()
        if s:
            cur.execute("""update dorilar set miqdori=miqdori + %s where id=%s""",(miqdori,s[0][0]))
            print("mavjud dori miqdori yangilandi")
        else:
            cur.execute("""insert into dorilar(nomi,make,miqdori,narxi,muddati) values (%s,%s,%s,%s,%s)""",
                        (nomi,make,miqdori,narxi,muddati))
            print("dori muvofaqiyatli qo'shildi!")
        conn.commit()
    except:
        conn.rollback()
        print("xato")



def wiev_dorilar():
    cur.execute(sql1)
    rows = cur.fetchall()
    table = PrettyTable(["ID", "NOMI", "MAKE", "MIQDORI", "NARXI", "MUDDATI"])
    for item in rows:
        table.add_row(item)
    print(table)


def view_xodimlar():
    cur.execute("select * from xodimlar")
    s = cur.fetchall()
    table= PrettyTable(["ID","ISMI","FAMILYASI","LAVOZIMI","TELEFONI","MAMOSHI"])
    for item in s:
        table.add_row(item)
    print(table)


def del_xodimlar():
    view_xodimlar()
    try:
        xodim_id=int(input("xodimlar id:"))
        cur.execute("delete from xodimlar where id = %s",(xodim_id,))
        conn.commit()
        print(f"xodim muvofaqiyatli o'chirildi ")
    except:
        print("faqat raqam kiriting")

def sotish():
    dori_name = input("sotib olmoqchi bolgan dori nomini kiriting ")
    cur.execute("select * from dorilar where nomi like %s", (f"{dori_name}%",))
    rows = cur.fetchall()
    if not rows:
        print("bunday dori mavjud emas!")
        return
    table = PrettyTable(["ID", "NOMI", "MAKE", "MIQDORI", "NARXI", "MUDDATI"])
    for item in rows:
        table.add_row(item)
    print(table)
    try:
        dori_id=int(input("sotmoqchi bo'lgan dori idsini kiriting"))
        sot_miqdor= int(input("sotiladigan miqdor:"))
        xodim_id=int(input("xodimlar id:"))
        cur.execute("select * from dorilar where id = %s",(dori_id,))
        dori=cur.fetchall()
        if not dori:
            print("bunday dori mavjud emas!")
        mavjud_miqdor,narx=dori
        if sot_miqdor>mavjud_miqdor:
            print("miqdor yetarli emas!")
            return
        jami=sot_miqdor*float(narx)
        cur.execute("""insert into sotuv(dori_id,xodim_id,miqdor,jami_narx) values (%s,%s,%s,%s)""",(dori_id,xodim_id,sot_miqdor,jami))
        conn.commit()
        print("sotuv muvofaqqiyatli amalga oshirildi!")
        print(f"jami summa:{jami} so'm")

    except:
        print("faqat rraqam kiriting!")


def delete_dori():
    dori_name = input("O'chirmoqchi bolgan dori nomini kiriting ")
    cur.execute("select * from dorilar where nomi like %s",(f"{dori_name}%",))
    rows = cur.fetchall()
    if not rows:
        print("bunday dori mavjud emas!")
        return
    table=PrettyTable(["ID","NOMI","MAKE","MIQDORI","NARXI","MUDDATI"])
    for item in rows:
        table.add_row(item)
    print(table)
    try:
        dori_id=int(input("O'chirmoqchi bolgan dori idsini kiriting:"))
        cur.execute("delete from dorilar where id = %s",(dori_id,))
        conn.commit()
        print(f"id.{dori_id} | {dori_name} muvoffaqiyatli o'chirildi")
    except:
        print("faqat raqam kiriting")

def update_dori():
    kod=input("tahrirlamoqchi bo'lgan dori nomini kiriting:")
    cur.execute("select * from dorilar where nomi like %s", (f"{kod}%",))
    rows = cur.fetchall()
    if not rows:
        print("bunday dori mavjud emas!")
        return
    table = PrettyTable(["ID", "NOMI", "MAKE", "MIQDORI", "NARXI", "MUDDATI"])
    for item in rows:
        table.add_row(item)
    print(table)
    try:
        dori_id = int(input("tahrirlamoqchi bolgan dori idsini kiriting:"))
        cur.execute("select * from dorilar where id = %s",(dori_id,))
        dori=cur.fetchone()
        if not dori:
            print("bunday idli dori mavjud emas!")
            return
        print(f"Id.{dori[0]}| nomi:{dori[1]}| make:{dori[2]}| narxi:{dori[4]}| muddati:{dori[5]}")
        print("1.nomi\n2.make\n3.narxi\n4.muddati\n5.breake")
        tanlov=input("qaysi field ni tahrirlamoqchisiz tanlovingiz:")
        if tanlov == "1":
            new_field=input("Yangi nom kiriting:")
            cur.execute("update dorilar set nomi = %s where id =%s ",(new_field,dori_id))

        elif tanlov == "2":
            new_field=input("Yangi make kiriting:")
            cur.execute("update dorilar set make = %s where id = %s",(new_field,dori_id))

        elif tanlov == "3":
            new_field=input("Yangi narxini kiriting:")
            cur.execute("update dorilar set narxi = %s where id = %s",(new_field,dori_id))

        elif tanlov == "4":
            new_field=input("Yangi muddatini kiriting:")
            cur.execute("update dorilar set muddati = %s where id = %s",(new_field,dori_id))
        elif tanlov== "5":
            return
        else:
            print("bunday tanlov mavjud emas!")
            return
        conn.commit()
        print("malumot muvofaqqiyatli tahrirlandi")
    except:
        print("faqat raqam kiriting")





def manger():
    while True:
        kod = input("1.dorilarni ko'rish\n2.xodimlarni ko'rish\n3.dori o'chirish\n4.dori qo'shish\n5.xodim qo'shish\n6.dori tahrirlash\n7.xodimni olib tashlash\n8.sotish\n9.break\n>:").strip()
        if kod == "1":
            wiev_dorilar()
        elif kod == "2":
            view_xodimlar()
        elif kod== "3":
            delete_dori()
        elif kod == "4":
            dori_qosh()
        elif kod == "5":
            xodim_qosh()
        elif kod == "6":
            update_dori()
        elif kod == "7":
            del_xodimlar()
        elif kod == "8":
            sotish()
        elif kod == "9":
            break
        else:
            print("bunday kod yo'q")



manger()
cur.close()
conn.close()
