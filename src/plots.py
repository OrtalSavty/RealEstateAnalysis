from ML import lr_model, X_test, y_test, df_encoded, df_ml
import matplotlib.pyplot as plt
import seaborn as sns



# חיזוי על סט המבחן מתוך המודל שיובא
y_pred = lr_model.predict(X_test)

#מחיר אמיתי מול מחיר חזוי
plt.figure(figsize=(8, 6))
plt.scatter(y_test, y_pred, alpha=0.5)
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2) 
plt.xlabel('Actual Price')
plt.ylabel('Predicted Price')
plt.title('Actual vs Predicted Prices')
plt.show()

#התפלגות השגיאות
residuals = y_test - y_pred
plt.figure(figsize=(8, 6))
plt.hist(residuals, bins=30, edgecolor='black')
plt.xlabel('Error Value (Residuals)')
plt.title('Distribution of Prediction Errors')
plt.show()

# גרפים מסוגים שונים המחיר אל מול כל אחת מהפיצ'רים


# נניח ויש לך טבלה שמכילה את הנתונים הנקיים או את סט המבחן/אימון
# אפשר להשתמש בטבלה המקורית המאוחדת, למשל all_data או X ו-y
# הנה דוגמה לציור פיזור של הפיצ'רים המרכזיים מול המחיר:

features_to_plot = ['area', 'floor', 'rooms']

for feature in features_to_plot:
    plt.figure(figsize=(8, 6))
    plt.scatter(df_encoded[feature], df_encoded['price'], alpha=0.5, color='purple')
    plt.xlabel(feature)
    plt.ylabel('Price')
    plt.title(f'Price vs {feature}')
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.show()
    
    # גרף עמודות: מחיר ממוצע לפי עיר
plt.figure(figsize=(10, 6))
df_ml.groupby('city')['price'].mean().sort_values(ascending=False).plot(kind='bar', color='skyblue', edgecolor='black')
plt.xlabel('City')
plt.ylabel('Average Price')
plt.title('Average Price by City')
plt.xticks(rotation=45, ha='right')
plt.grid(axis='y', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.show()