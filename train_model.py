import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import LabelEncoder
import pickle
import os

def train():
    df = pd.read_csv('dataset.csv')
    
    le_category = LabelEncoder()
    le_mood = LabelEncoder()
    
    df['Category_Encoded'] = le_category.fit_transform(df['Category'])
    df['Mood_Encoded'] = le_mood.fit_transform(df['Mood'])
    
    X = df[['Category_Encoded', 'Mood_Encoded']]
    y = df['Color']
    
    clf = DecisionTreeClassifier(random_state=42)
    clf.fit(X, y)
    
    with open('model.pkl', 'wb') as f:
        pickle.dump({
            'model': clf,
            'le_category': le_category,
            'le_mood': le_mood
        }, f)
        
    print("Model trained and saved as model.pkl")

if __name__ == "__main__":
    train()
