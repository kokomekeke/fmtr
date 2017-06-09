from equipments.parameters_parser import get_parameters
import time

parameters = get_parameters(["start_f", "stop_f", "rbw_f", "vbw_f", "vbw_mode_f", "avg_f",
                              "ip_addr_f", "port_f", "avg_stat",
                             "avg_mode_f", "avg_f", "avg_time_f", "ref_level_f"])

for x in range(0, 1):
    print(x)
    time.sleep(1)
