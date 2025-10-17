import pandas as pd
import numpy as np

class Validate:
    def __init__(self):
        self.empties = []

    def validate_int(self,col):
        output = []
        for idx in range(len(col)):
            if np.isnan(col[idx]):
                output.append(0)
                self.empties.append(idx)
            else:
                op = int(col[idx])
                output.append(op)
        return output
    
    def validate_time_column(self,col):
        output = []
        for idx in range(len(col)):
            filled_time = str(int(col[idx])).zfill(4)
            minutes = int(filled_time[2:])%60
            hours = int(int(filled_time[:2]) + int(filled_time[2:])/60)%24
            output.append(hours*100+minutes)
        return output
    
    def validate_time(self,time):
        minutes = time%100
        hours = (int(time/100) + int(minutes/60))%24
        return hours*100+(minutes)%60
    
    def validate_category(self,col):
        output = []
        for idx in range(len(col)):
            if str(col[idx]) == None or str(col[idx]) == '':
                self.problems.append(f'row {idx} is missing a category label')
            else:
                output.append(col[idx])
        return output
    
    def validate_delays(self,scheduled,actual,delay):
        output = []
        for idx in range(len(scheduled)):
            if actual[idx] == delay[idx] == 0:
                output.append(self.validate_time(scheduled[idx]))
            elif actual[idx] == 0:
                output.append(self.time_adder(scheduled[idx],delay[idx]))
            elif delay[idx] == 0:
                output.append(self.validate_time(scheduled[idx]))
            else:
                output.append(self.validate_time(actual[idx]))
        return output
    
    def time_adder(self,time_a,time_b):
        return self.validate_time(self.validate_time(time_a) + self.validate_time(time_b))
    
    def validate_df(self,fr,labels,expected_labs):
        valid = pd.DataFrame()
        for idx,type in labels.items():
            match type:
                case 'int':
                    valid[expected_labs[idx]] = self.validate_int(fr[idx])
                case 'category':
                    valid[expected_labs[idx]] = self.validate_category(fr[idx])
                case 'time':
                    valid[expected_labs[idx]] = self.validate_time_column(self.validate_int(fr[idx]))
        valid['DEPARTURE_TIME'] = self.validate_delays(valid['SCHEDULED_DEPARTURE'],valid['DEPARTURE_TIME'],valid['DEPARTURE_DELAY'])
        valid['ARRIVAL_TIME'] = self.validate_delays(valid['SCHEDULED_ARRIVAL'],valid['ARRIVAL_TIME'],valid['ARRIVAL_DELAY'])
        return valid


expected_labels = {
    'YEAR':'YEAR',
    'MONTH':'MONTH',
    'DAY_OF_MONTH':'DAY',
    'DAY_OF_WEEK':'DAY_OF_WEEK',
    'ORIGIN':'ORG_AIRPORT',
    'DEST':'DEST_AIRPORT',
    'CRS_DEP_TIME':'SCHEDULED_DEPARTURE',
    'DEP_TIME':'DEPARTURE_TIME',
    'DEP_DELAY':'DEPARTURE_DELAY',
    'CRS_ARR_TIME':'SCHEDULED_ARRIVAL',
    'ARR_TIME':'ARRIVAL_TIME',
    'ARR_DELAY':'ARRIVAL_DELAY'
}
label_types = {
    'YEAR':'int',
    'MONTH':'int',
    'DAY_OF_MONTH':'int',
    'DAY_OF_WEEK':'int',
    'ORIGIN':'category',
    'DEST':'category',
    'CRS_DEP_TIME':'time',
    'DEP_TIME':'time',
    'DEP_DELAY':'int',
    'CRS_ARR_TIME':'time',
    'ARR_TIME':'time',
    'ARR_DELAY':'int'
}

df = pd.DataFrame(pd.read_csv('T_ONTIME_REPORTING.csv'))
validate = Validate()

valid = validate.validate_df(df,label_types,expected_labels)

valid_departures = valid[valid['ORG_AIRPORT'] == 'LAX']

valid_departures.to_csv('cleaned_data.csv',index=True)

print('cleaned_data.csv has been created')