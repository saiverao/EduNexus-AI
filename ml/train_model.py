"""Reproducible synthetic benchmark. Validation selects model; test set is untouched until evaluation."""
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from ml.preprocessing import FEATURES, SEED

ROOT=Path(__file__).resolve().parents[1]

def metrics(y,p): return {'MAE':round(float(mean_absolute_error(y,p)),4),'RMSE':round(float(np.sqrt(mean_squared_error(y,p))),4),'R2':round(float(r2_score(y,p)),4)}

def train():
    rng=np.random.default_rng(SEED); n=1600
    data=pd.DataFrame({k:rng.uniform(25,100,n) for k in FEATURES})
    data['study_hours']=rng.uniform(0,8,n)
    data['final_marks']=np.clip(.30*data.previous_marks+.16*data.attendance+2.2*data.study_hours+.12*data.assignments+.19*data.internal+.13*data.prior_performance+rng.normal(0,5,n),0,100)
    for k in FEATURES: data.loc[rng.choice(n,16,replace=False),k]=np.nan
    (ROOT/'datasets').mkdir(exist_ok=True)
    data.to_csv(ROOT/'datasets/student_performance_synthetic.csv',index=False)
    data=data.drop_duplicates().dropna(subset=['final_marks'])
    X=data[FEATURES]; y=data.final_marks
    Xdev,Xtest,ydev,ytest=train_test_split(X,y,test_size=.2,random_state=SEED)
    Xtrain,Xval,ytrain,yval=train_test_split(Xdev,ydev,test_size=.25,random_state=SEED)
    models={'Linear Regression':LinearRegression(),'Random Forest':RandomForestRegressor(n_estimators=120,max_depth=12,random_state=SEED,n_jobs=-1),'Decision Tree':DecisionTreeRegressor(max_depth=8,min_samples_leaf=8,random_state=SEED)}
    fitted={}; validation={}
    for name,model in models.items():
        pipeline=make_pipeline(SimpleImputer(strategy='median'),model).fit(Xtrain,ytrain)
        validation[name]=metrics(yval,pipeline.predict(Xval)); fitted[name]=pipeline
    best=min(validation,key=lambda name:validation[name]['RMSE'])
    # Freeze selection before touching the holdout test partition.
    evaluations={}
    for name,pipeline in fitted.items():
        pipeline.fit(Xdev,ydev); evaluations[name]=metrics(ytest,pipeline.predict(Xtest))
    output=ROOT/'ml/trained_models'; output.mkdir(parents=True,exist_ok=True)
    joblib.dump(fitted[best],output/'performance.joblib')
    report={'dataset':'Synthetic educational demonstration; not validated on real students','seed':SEED,'records':len(data),'split':{'train':len(Xtrain),'validation':len(Xval),'test':len(Xtest)},'features':FEATURES,'selection':'Lowest validation RMSE; refit on train + validation','selected_model':best,'validation':validation,'test':evaluations}
    (output/'metrics.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))

if __name__=='__main__': train()
