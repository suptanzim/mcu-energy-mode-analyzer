import os
import sys
import matplotlib.pyplot as plt

ENERGY_MODE_0 = "EM0"
ENERGY_MODE_1 = "EM1"
ENERGY_MODE_2 = "EM2"
ENERGY_MODE_3 = "EM3"
ENERGY_MODE_4 = "EM4"

COL_MCU = "MCU"
COL_ENERGY_MODE = "Energy Mode"
COL_CLOCK_FREQ = "Clock Frequency (MHz)"
COL_OPERATING_TEMP = "Operating Temperature"
COL_VDD_SUPPLY = "VDD Supply (V)"
COL_CURRENT_CONS = "Current Consumption (uA/MHz)"


def get_valid_int(prompt, min_val, max_val):
   
    while True:
        user_input = input(prompt).strip()
        try:
            value = int(user_input)
            if min_val <= value <= max_val:
                return value
            else:
                print("Error: invalid value. Please try again..")
        except ValueError:
            print(f"Error: {user_input} is not a number. Please try again..")


def get_csv_filepath(prompt):
  
    while True:
        filepath = input(prompt).strip()
        if filepath.lower() == 'q':
            print("Exiting program. Goodbye!")
            sys.exit(0)
            
        if not os.path.exists(filepath):
            print(f"{filepath} does not exist.")
        elif not filepath.lower().endswith(".csv"):
            print(f"{filepath} is not a CSV file.")
        else:
            return filepath


def add_power_to_dataset(dataset, mcu_name, power_val):
   
    if mcu_name not in dataset:
        dataset[mcu_name] = []
    dataset[mcu_name].append(power_val)


def print_power_report(energy_mode, dataset, freq_index, all_frequencies):
  
    selected_freq = all_frequencies[freq_index]
    print(f"\n{energy_mode} Power Consumption Report at {selected_freq} MHz")
    print(f"{'MCU Family':>12} | {'Power Consumption':<18}")
    print("-" * 13 + "|" + "-" * 19)

    min_power = None
    best_mcu = None

    for mcu, power_list in dataset.items():
        if freq_index < len(power_list):
            power = power_list[freq_index]
            print(f"{mcu:>12} | {power:>10.3f} uW")
            
            if min_power is None or power < min_power:
                min_power = power
                best_mcu = mcu

    if best_mcu is not None:
        print(f"\nMost power-efficient MCU in {energy_mode} at {selected_freq} MHz: {best_mcu}")
    else:
        print(f"\nNo data available for {energy_mode} at {selected_freq} MHz.")


def plot_power_consumption(energy_mode, dataset, all_frequencies, folder_path):
 
    plt.figure(figsize=(8, 5))
    
    for mcu, power_list in dataset.items():
        freqs = all_frequencies[:len(power_list)]
        plt.plot(freqs, power_list, marker='o', markersize=4, label=mcu)

    plt.title(f"{energy_mode} Power Consumption Plot")
    plt.xlabel("Clock Frequency (MHz)")
    plt.ylabel("Power Consumption (uW)")
    plt.legend(loc="upper left")
    plt.tight_layout()

    
    pdf_filename = f"{energy_mode}-PowerConsumption.pdf"
    save_path = os.path.join(folder_path, pdf_filename) if folder_path else pdf_filename
    
    plt.savefig(save_path)
    print(f"Plot saved to {save_path}. Close plot window to continue...")
    plt.show()


def main():
  
    em0_dataset = {}
    em1_dataset = {}
    em2_dataset = {}
    em3_dataset = {}
    em4_dataset = {}
    all_frequencies = []

    print("Welcome to the MCU Energy Mode Analyzer!")

    while True:
        csv_path = get_csv_filepath("Enter dataset file location, or 'q' to quit: ")
        folder_path = os.path.dirname(csv_path)

        csv_file = open(csv_path, "r")
        lines = csv_file.readlines()

        header = lines[0].strip().split(",")
        mcu_idx = header.index(COL_MCU)
        em_idx = header.index(COL_ENERGY_MODE)
        freq_idx = header.index(COL_CLOCK_FREQ)
        vdd_idx = header.index(COL_VDD_SUPPLY)
        curr_idx = header.index(COL_CURRENT_CONS)

        for i in range(1, len(lines)):
            line = lines[i].strip()
            if not line:
                continue
                
            row = line.split(",")
            mcu_name = row[mcu_idx].strip()
            energy_mode = row[em_idx].strip()
            freq = float(row[freq_idx].strip())
            vdd = float(row[vdd_idx].strip())
            curr = float(row[curr_idx].strip())

            if freq not in all_frequencies:
                all_frequencies.append(freq)

            power = curr * vdd * freq

            if energy_mode == ENERGY_MODE_0:
                add_power_to_dataset(em0_dataset, mcu_name, power)
            elif energy_mode == ENERGY_MODE_1:
                add_power_to_dataset(em1_dataset, mcu_name, power)
            elif energy_mode == ENERGY_MODE_2:
                add_power_to_dataset(em2_dataset, mcu_name, power)
            elif energy_mode == ENERGY_MODE_3:
                add_power_to_dataset(em3_dataset, mcu_name, power)
            elif energy_mode == ENERGY_MODE_4:
                add_power_to_dataset(em4_dataset, mcu_name, power)
            else:
                print(f"Warning: energy mode {energy_mode} is not supported")

        selected_em_num = get_valid_int("Choose an energy mode (0-4) to analyze: ", 0, 4)
        
        datasets = [em0_dataset, em1_dataset, em2_dataset, em3_dataset, em4_dataset]
        em_names = [ENERGY_MODE_0, ENERGY_MODE_1, ENERGY_MODE_2, ENERGY_MODE_3, ENERGY_MODE_4]
        
        selected_dataset = datasets[selected_em_num]
        selected_em_str = em_names[selected_em_num]

        print("Choose a clock frequency to analyze:")
        for idx in range(len(all_frequencies)):
            print(f"{idx + 1}: {all_frequencies[idx]}")

        freq_choice = get_valid_int("", 1, len(all_frequencies))
        selected_freq_idx = freq_choice - 1

        print_power_report(selected_em_str, selected_dataset, selected_freq_idx, all_frequencies)
        plot_power_consumption(selected_em_str, selected_dataset, all_frequencies, folder_path)

        em0_dataset.clear()
        em1_dataset.clear()
        em2_dataset.clear()
        em3_dataset.clear()
        em4_dataset.clear()
        all_frequencies.clear()
        csv_file.close()
        print()


if __name__ == "__main__":
    main()
