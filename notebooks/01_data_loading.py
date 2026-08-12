# עבודה עם טבלאות נתונים
import pandas as pd
import numpy as np
# איתור וקריאת קבצים מרובים מתיקיות המחשב
import glob 
import os


# נתיב אל הקבצים של הנתונים
path = "../data/raw"
#מאתר את כל הקבצים עם סיומת csv
# הכוכבית מסמנת שנראה את כל הקבצים עם הסיומת הבאה בתוך הנתיב ששמנו
# רשימה של כל הכתובות של הקבצי נתונים שלנו
all_files = glob.glob(os.path.join(path,"*.csv"))

# ניייצר רשימה ריקה שבתוכה נשמור את כל הטבלאות לפני שנאחד אותם
df_list = []


# מעבר על כל הנתיבים
for file in all_files:
    # נחריז שהקוד הבא עלול לזרוק שגיע אם פייתון לא תצליח לקרוא את הנתונים בצורה תקינה    
    try:
        # קריאה של הקובץ מהנתיב הנוכחי והגדרה שהקובץ לא יתפקשש גם אם הוא בעברית        
        # נשמור את הקובץ שקראנו במשתנה עזר זמני        
        # file, encoding_errors='ignore' אומר לפייתון להתעלם מתווים בעיתיים
        # encoding='utf-8' אומר לפייתון שהקובץ יכיל נתונים בעברית אז שלא יבלגן אותם
        df = pd.read_csv(file, encoding_errors='ignore', encoding='utf-8')
            
               #נוציא את שם הקובץ בלי השם הנתיב        
        file_name = os.path.basename(file)
        # נחתוך את ההתחלה הקבועה        
        city_name_not_final1 = file_name.replace("deals_no_address_", "")
         # נחחליף את כל המקף תחתון ברווחים        
        city_name_not_final2 = city_name_not_final1.replace("_", " ")
    # נהפוך את המחרוזת לרשימה של מילים        
        words_list = city_name_not_final2.split()
         
    # נעבור על כל המילים במחרוזת       
        for word in words_list:
        # ניקח את הכל מלבד המילה האחרונה            
            city_name = " ".join(words_list[:-1])
            # ניקח את מספר המועצה            
            council_number = ("".join(words_list[-1])).split('.')[0]
        # הוספת העיר לקובץ        
        df['city'] = city_name
        # הוספת מספר המועצה        
        df['Council Number'] = council_number
        
        # הוספה של הקובץ למשתנה הטבלאות שלנו        
        df_list.append(df)
        
    # אם יש שגיאה והקובץ נפל תזרוק שגיאה ותמשיך אל תיפול    
    except Exception as e:
        print(f"could not read {file}: {e}")

# חיבור של כל הטבלאות ששמרנו לטבלת נתונים אחת גדולה
# ignore_index=True הגדרנו שיתעלם מהאינדקסים בטבלה ויעשה אינדקסים חדשים שהטבלה תיהיה מסודרת
all_data = pd.concat(df_list, ignore_index=True)

# נסדר את השמות לאנגלית
# מתן שמות חדשים ונקיים באנגלית לעמודות
all_data.columns = ['id','address','area','date', 'price','Block and parcel','Transaction type','rooms','floor', 'A trend of change', 'city', 'Council Number']


# ניקוי עמודת המחיר
# הסרת סימני מטבע (₪), פסיקים או רווחים והמרה למספר
# astype המרה למחרוזת
# replace החלפה של הסימנים שלא נרצה כמו מטבע ופסיקים לרווחים
# .str.strip() הסרה של הרווחים המיותרים  
# pd.to_numeric המרה למספר
all_data['price'] = all_data['price'].astype(str).str.replace('₪', '', regex=True)
all_data['price'] = all_data['price'].str.replace(',', '', regex=True).str.strip()
all_data['price'] = pd.to_numeric(all_data['price'], errors='coerce')


# מחיקה של העמודת כתובת
all_data = all_data.drop(columns= 'address')

# מחיקת עמודה של שינוי לאורך זמן 'A trend of change'
all_data = all_data.drop(columns= 'A trend of change')

# שמירה של המילים שנרצה להחליף מהנתונים
missing_values_list = ["לא ידוע", "ללא תיכנון", "לא ידוע ", "nan", "NaN"]
# החלפה של כל הנתונים "לא ידוע" לnan
all_data.replace(missing_values_list, np.nan, inplace=True)


# הורדת שורות שסוג הנכס שלהם NAN
all_data.dropna(subset=['Transaction type'], inplace=True)

# הוספת עמודה של מחיר למטר מרובע
all_data['price per sqm'] = all_data['price'] / all_data['area']

# המרה של עמודת חדרים למספר
all_data['rooms'] = pd.to_numeric(all_data['rooms'], errors='coerce')

# הורדת שורות שהמספר החדרים שלהם NAN
all_data.dropna(subset=['rooms'], inplace=True)
 
# מחיר לחדר
all_data['price per room'] = all_data['price'] / all_data['rooms']


# פיצול עמודת Block and parcel כדי שנוכל להשתמש במספר הגוש בגרפים
# ניגש לעמודה Block and parcel ב-all_data נהפוך אותה למחרוזת ונפריד את החלקים המופרדים עם "-"
# הפקודה expand=True  אומרת לפייתון לקחת את החלקים המפוצלים ולהפוך אותם לטבלה
split_block = all_data['Block and parcel'].str.split('-', expand=True)

# הוספת העמודות החדשות לטבלה עם שמות מתאימים

# מספר הגוש
all_data['Block'] = split_block[0]
# מספר חלקה
all_data['Parcel'] = split_block[1]
# תת חלקה
all_data['Sub-parcel'] = split_block[2]

# מחיקת העמודה המאוחדת מהטבלת הנתונים
all_data = all_data.drop(columns=['Block and parcel'])


# הגדרת מילון מיפוי שממיר כל צורות הכתיב (מילים ומספרים) למספר אחיד
# הגדרת מילון מיפוי שממיר את כל צורות הכתיב לשם אחיד בעברית
floor_mapping = {
    'קומת קרקע': 'קומת קרקע', 
    'קומה 0': 'קומת קרקע',
    'ראשונה': 'ראשונה', 
    'קומה 1': 'ראשונה',
    'שניה': 'שניה', 
    'קומה 2': 'שניה',
    'שלישית': 'שלישית', 
    'קומה 3': 'שלישית',
    'רביעית': 'רביעית', 
    'קומה 4': 'רביעית',
    'חמישית': 'חמישית', 
    'קומה 5': 'חמישית',
    'שישית': 'שישית', 
    'קומה 6': 'שישית',
    'שביעית': 'שביעית', 
    'קומה 7': 'שביעית',
    'שמינית': 'שמינית', 
    'קומה 8': 'שמינית',
    'תשיעית': 'תשיעית', 
    'קומה 9': 'תשיעית',
    'עשירית': 'עשירית', 
    'קומה 10': 'עשירית',
    'אחת עשרה': 'אחת עשרה', 
    'קומה 11': 'אחת עשרה',
    'שתים עשרה': 'שתים עשרה', 
    'קומה 12': 'שתים עשרה',
    'שלוש עשרה': 'שלוש עשרה', 
    'קומה 13': 'שלוש עשרה',
    'חמש עשרה': 'חמש עשרה', 
    'קומה 15': 'חמש עשרה',
    'שש עשרה': 'שש עשרה', 
    'קומה 16': 'שש עשרה',
    'שבע עשרה': 'שבע עשרה', 
    'קומה 17': 'שבע עשרה',
    'שמונה עשרה': 'שמונה עשרה', 
    'קומה 18': 'שמונה עשרה',
    'עשרים ושלוש': 'עשרים ושלוש', 
    'קומה 23': 'עשרים ושלוש',
    'עשרים וארבע': 'עשרים וארבע', 
    'קומה 24': 'עשרים וארבע',
    'עשרים וחמש': 'עשרים וחמש', 
    'קומה 25': 'עשרים וחמש',
}


# החלת המיפוי על עמודת הקומות
all_data['floor'] = all_data['floor'].map(floor_mapping)


# בדיקה כמה שורות ועמודות יש לנו בטבלת הנתונים הגדולה
print("shape:", all_data.shape)
print("")

# הוצאה של ה5 שורות הראשונות מהטבלה כדי להבין איך היא נראת
print(all_data.head())
# נבדוק כמה ערכים ריקים יש בטבלה
isnull = all_data.isnull()
# נדפיס כמה סה"כ ערכים חסרים יש
print("\nThe number of missing values ​​is:\n" ,isnull.sum())
# נדפיס סיכום סטטיסטי של הנתונים
statistical = all_data.describe()



# יצירת קובץ שישמור את כל הנתונים בנקיים כדי שנשתמש בכם ליצירת הדשבורדים
all_data.to_csv('../data/processed/cleaned_data.csv', index=False, encoding='utf-8-sig')
