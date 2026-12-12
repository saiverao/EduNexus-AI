import json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from ml.preprocessing import FEATURES, SEED
from ml.train_model import metrics, ROOT

if __name__=='__main__':
    data=pd.read_csv(ROOT/'datasets/student_performance_synthetic.csv').drop_duplicates().dropna(subset=['final_marks'])
    _,Xtest,_,ytest=train_test_split(data[FEATURES],data.final_marks,test_size=.2,random_state=SEED)
    model=joblib.load(ROOT/'ml/trained_models/performance.joblib')
    print(json.dumps(metrics(ytest,model.predict(Xtest)),indent=2))
