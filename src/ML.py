# עבודה עם טבלאות נתונים
import pandas as pd
import numpy as np
# חלוקת הנתונים
from sklearn.model_selection import train_test_split
#אימון המודלים
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV
from sklearn.ensemble import RandomForestRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt


# טעינת הנתונים מקובץ ה-CSV הנקי
all_data = pd.read_csv('../data/processed/cleaned_data.csv')


# העתקת הנתונים כדי לא לפגוע בטבלה המקורית שלך
df_ml = all_data.copy()



# יצירת מילון להחלפת שמות הקומות למספר
floor_to_num = {
    'קומת קרקע': 0, 'ראשונה': 1, 'שניה': 2, 'שלישית': 3, 'רביעית': 4,
    'חמישית': 5, 'שישית': 6, 'שביעית': 7, 'שמינית': 8, 'תשיעית': 9,
    'עשירית': 10, 'אחת עשרה': 11, 'שתים עשרה': 12, 'שלוש עשרה': 13,
    'חמש עשרה': 15, 'שש עשרה': 16, 'שבע עשרה': 17, 'שמונה עשרה': 18,
    'עשרים ושלוש': 23, 'עשרים וארבע': 24, 'עשרים וחמש': 25
}

# החלפת שמות הקומות מעברית למספרים
df_ml['floor'] = df_ml['floor'].map(floor_to_num)


# ברשימה של העמודות שנרצה לשמור בדאטה החדשה שנעבוד עליה
columns_for_model = ['area', 'rooms', 'floor', 'city', 'Transaction type', 'price']
# שליפת העמודות הספיציפיות שכתבנו ברשימה מיקודם והסרה של השורות עם הערכים החסרים
df_model = df_ml[columns_for_model].dropna()

# הפיכת עמודות עיר\סוג נכס למשתנים קטגורייאלים(אמת\שקר)
df_encoded = pd.get_dummies(df_model, columns=['city', 'Transaction type'], drop_first=True)


# הגדרת X (פיצ'רים) ו-y (מטרה)
# כל הדאטה מלבד עמודת המחיר והעמודה הראשונה שהיא אינדקס
X = df_encoded.drop('price', axis=1)
# רק עמודת המחיר (כי זה מה שאנחנו רוצים לחזות)
y = df_encoded['price']


#חלוקת הנתונים 20% מבחן 80% אימון
X_temp, X_test, y_temp, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
# חלוקת האימון ל-60% אימון ו-20% ולידציה
X_train, X_val, y_train, y_val = train_test_split(X_temp, y_temp, test_size=0.25, random_state=42)


# נדפיס את התוצאות כדי לוודא שהחלוקה עבדה כמו שצריך
print("Total dataset size: " ,len(X))
print("Train set (60%): " ,len(X_train) , "rows")
print("Validation set (20%) :" ,len(X_val) ,"rows")
print("Test set (20%) :" , len(X_test) , "rows")



# יצירת המודל רגרסיה לינארית
lr_model = LinearRegression()

# אימון המודל
lr_model.fit(X_train, y_train)

#הרצת הולידציה
y_val_pred = lr_model.predict(X_val)

# הערכת ביצועים
# חישוב שורש שגיאה ריבועית ממוצעת (RMSE) - בכמה שקלים המודל טועה בממוצע
rmse_lr = np.sqrt(mean_squared_error(y_val, y_val_pred))

# חישוב מדד R-squared - אחוז השונות המוסברת
r2_lr = r2_score(y_val, y_val_pred)

print("\n--- Linear Regression (Baseline) Results on Validation Set ---")
print(f"RMSE: {rmse_lr:,.2f} NIS")
print(f"R-squared Score: {r2_lr:.4f}")




# מגדירים את ה"תפריט" של הפרמטרים שנרצה לבדוק
param_grid = {
    'n_estimators': [100, 200],
    'max_depth': [10, 15, 20, None],
    'min_samples_split': [2, 5, 10],
    'min_samples_leaf': [1, 2, 4]
}

#יצירת  מודל יער אקראי
rf_model = RandomForestRegressor(random_state=42)

# מריץ את כל השילובים האפשרים 
rf_model = GridSearchCV(estimator=rf_model, param_grid=param_grid, cv=5, scoring='r2', n_jobs=-1)

# אימון המודל
rf_model.fit(X_train, y_train)

# שולפים את השילוב המנצח
print("\n--- Random Forest Best Parameters ---")
# מעבר בלולאה על המילון והדפסה של כל פרמטר בשורה נפרדת
for param, value in rf_model.best_params_.items():
    print(f"- {param}: {value}")

print(f"\nThe best CV R-squared score was: {rf_model.best_score_:.4f}")

# נשמור את המודל המנצח ולהשתמש בו ישר על סט הוולידציה
best_rf_model = rf_model.best_estimator_


#בהרצת הולידיציה
y_val_pred_rf = best_rf_model.predict(X_val)

#הערכת ביצועים למודל החדש
rmse_rf = np.sqrt(mean_squared_error(y_val, y_val_pred_rf))
r2_rf = r2_score(y_val, y_val_pred_rf)

print("\n--- Rimportancesandom Forest Results on Validation Set ---")
print(f"RMSE: {rmse_rf:,.2f} NIS")
print(f"R-squared Score: {r2_rf:.4f}")



# נרמול הנתונים
scaler = StandardScaler()

# לומדים את קנה המידה מנתוני האימון ומתאימים אותם
X_train_scaled = scaler.fit_transform(X_train)

# מתאימים גם את נתוני הוולידציה לאותו קנה מידה בדיוק
X_val_scaled = scaler.transform(X_val)

# בדיקת ערכים שונים ל-K על סט הוולידציה והאימון
# מתחילים מ-3 כדי לעקוף אוטומטית את ה-Overfitting של K=1 ו-K=2
k_values = range(3, 31) 
train_r2_scores = []
val_r2_scores = []

best_k = 3
best_score = -float('inf')
best_rmse = float('inf')

# נעבור על כל מספרי ה-K שהגדרנו
for k in k_values:
    knn_temp = KNeighborsRegressor(n_neighbors=k)
    knn_temp.fit(X_train_scaled, y_train)
    
    # חיזוי וחישוב R-squared עבור נתוני האימון   
    y_train_pred_temp = knn_temp.predict(X_train_scaled)
    train_score = r2_score(y_train, y_train_pred_temp)
    train_r2_scores.append(train_score)
    
    # חיזוי וחישוב R-squared עבור נתוני הוולידציה   
    y_val_pred_temp = knn_temp.predict(X_val_scaled)
    val_score = r2_score(y_val, y_val_pred_temp)
    val_r2_scores.append(val_score)
    
    # שמירת ה-K המנצח (לפי הציון הגבוה ביותר בוולידציה)   
    if val_score > best_score:
        best_score = val_score
        best_k = k
        best_rmse = np.sqrt(mean_squared_error(y_val, y_val_pred_temp))

# ציור הגרף הכפול כדי לראות את ההבדל בין האימון לוולידציה
plt.figure(figsize=(10, 6))
plt.plot(k_values, train_r2_scores, marker='o', linestyle='-', color='blue', linewidth=2, label='Train R-squared')
plt.plot(k_values, val_r2_scores, marker='o', linestyle='-', color='teal', linewidth=2, label='Validation R-squared')
plt.xlabel('K Value (Number of Neighbors)')
plt.ylabel('R-squared')
plt.title('KNN Performance: Train vs. Validation')
plt.legend()
plt.grid(True, linestyle='--', alpha=0.5)
plt.show()

print(f"\n--- KNN ---")
print(f"The best K is: {best_k}")
print(f"RMSE: {best_rmse:,.2f} NIS")
print(f"R-squared: {best_score:.4f} and RMSE: {best_rmse:,.2f} NIS")


# יצירת מודל ה-KNN הסופי עם ה-K שנמצא כמנצח
knn_model = KNeighborsRegressor(n_neighbors=best_k)
#אימון המודל על הנתונים המנורמלים
knn_model.fit(X_train_scaled, y_train)

#הרצת הוולידציה
y_val_pred_knn = knn_model.predict(X_val_scaled)
#הערכת ביצועים

rmse_knn = np.sqrt(mean_squared_error(y_val, y_val_pred_knn))
r2_knn = r2_score(y_val, y_val_pred_knn)


# הדפסת השוואה כדי לראות את ההבדל בין המודלים
print("\n--- Model Comparison ---")
print(f"Linear Regression RMSE: {rmse_lr:,.2f} | R-squared: {r2_lr:.4f}")
print(f"Random Forest RMSE:     {rmse_rf:,.2f} | R-squared: {r2_rf:.4f}")
print(f"KNN Regressor RMSE:     {rmse_knn:,.2f} | R-squared: {r2_knn:.4f}")



# מבחן התוצאה הסופי (Test Set) למודל המנצח

# בקשת תחזיות מהמודל המנצח (רגרסיה לינארית) על נתוני המבחן הסופיים
y_test_pred = lr_model.predict(X_test)

# הערכת ביצועים סופית
rmse_lr_test = np.sqrt(mean_squared_error(y_test, y_test_pred))
r2_lr_test = r2_score(y_test, y_test_pred)

print("\n*** FINAL EXAM: Linear Regression on Test Set ***")
print(f"Final RMSE: {rmse_lr_test:,.2f} NIS")
print(f"Final R-squared Score: {r2_lr_test:.4f}")


# ניתוח חשיבות משתנים

#שואלים את המודל איזה עמודות  עזרו לו הכי הרבה
importances = best_rf_model.feature_importances_
# שמירת כל העמודות שלנו
feature_names = X.columns
# מסדרים את הטבלה שליד כל שם עמודה יופיע ציון ההשפעה שלה על המודל
feature_importance_df = pd.DataFrame({'Feature': feature_names, 'Importance': importances})
# סידור הטבלה  מהגבוהה לנמוך
feature_importance_df = feature_importance_df.sort_values(by='Importance', ascending=False)

print("\n--- Feature Importance (What affects price the most?) ---")
print(feature_importance_df)




import joblib
import os

# לפני שנשמור נוודא שקיימת תיקייה לשמירת מודלים
os.makedirs('../models', exist_ok=True)

#שמירת המודל לקובץ
joblib.dump(lr_model, '../models/real_estate_model.pkl')

print("\nModel saved successfully in ../models/real_estate_model.pkl")


# שימוש עתידי
#import joblib
# טעינת המודל מהקובץ
#loaded_model = joblib.load('../models/real_estate_model.pkl')
# prediction = loaded_model.predict(some_new_data)

