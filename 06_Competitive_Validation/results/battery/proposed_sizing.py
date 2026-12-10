"""Necessary steady-state checks for a proposed V2; no cycle simulation claim."""
import json
import math

def checks():
    rows=[]
    for bypassed in range(4):
        cells=320-20*bypassed
        ocv=cells*3.13
        # Source high DC-resistance bound plus two contacts per remaining
        # module, common path contacts and one shunt per removed module.
        contacts=2*(16-bypassed)+3+bypassed
        resistance=cells*.00065+contacts*.0004
        watts=62500/(.985*.986)
        current=2*watts/(ocv+math.sqrt(ocv*ocv-4*resistance*watts))
        terminal=ocv-current*resistance
        rows.append({'bypassed_modules':bypassed,'active_cells_in_branch':cells,
                     'OCV_at_SOC_0p1_V':ocv,'contact_count_in_modeled_path':contacts,
                     'resistance_ohm':resistance,'AC_branch_request_kW':62.5,
                     'required_cell_current_A':current,'terminal_voltage_V':terminal,
                     'proposed_parallel_current_limit_A':100,'current_guard':current<=100,
                     'power_per_EPC_kW':watts/2000,'individual_EPC_power_guard':watts/2000<=57.7,
                     'discharge_voltage_guard':200<=1050<=1400 and .02*1050+10<=terminal<=1348})
    return rows

if __name__=='__main__':
    print(json.dumps({'status':'ALgebraic sizing only; V2 has not been simulated or tested',
                      'checks':checks()},indent=2))
