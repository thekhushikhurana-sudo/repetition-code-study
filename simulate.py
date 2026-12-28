import random
import qsharp
import matplotlib.pyplot as plt

qsharp.init(project_root=".")


def majority_vote(bits):
    ones = sum(bits)
    total = len(bits)

    if ones * 2 == total:           # tie situation
        return random.choice([0, 1])

    return 1 if ones > total // 2 else 0


def run_shots(logical_bit, distance, delay, num_shots=400):
    code_fails = 0
    ref_fails = 0

    i = 0
    while i < num_shots:
        # run the Q# simulation
        raw = qsharp.eval(f"Repetition.RunRepetition({logical_bit}, {distance}, {delay})")

        results = []
        for b in raw:
            results.append(1 if b else 0)

        # pull out code qubits and the reference qubit
        code_qubits = []
        for j in range(distance):
            code_qubits.append(results[2 * j])

        reference = results[-1]

        if majority_vote(code_qubits) != logical_bit:
            code_fails = code_fails + 1

        if reference != logical_bit:
            ref_fails = ref_fails + 1

        i = i + 1   # old school increment

    return code_fails / num_shots, ref_fails / num_shots


def main():
    distances = [3,4,5,6,7,8]
    delay = 1
    shots = 400

    code_rates = []
    ref_rates = []

    print("Running repetition code simulations...\n")

    for d in distances:
        code_err, ref_err = run_shots(0, d, delay, shots)

        print(f"d={d}  code error = {code_err:.4f}   bare qubit = {ref_err:.4f}")

        code_rates.append(code_err)
        ref_rates.append(ref_err)

    # Plot it
    plt.figure(figsize=(8, 6))

    x = distances
    y1 = code_rates
    y2 = ref_rates

    plt.semilogy(x, y1, marker="o", color="royalblue", label="repetition code")
    plt.semilogy(x, y2, marker="s", linestyle="--", color="gray", label="single qubit")

    plt.xlabel("code distance d")
    plt.ylabel("logical error rate")
    plt.title("Repetition Code - Error Rate vs Distance")
    plt.grid(True, alpha=0.35)
    plt.legend()

    plt.savefig("repetition_results.png")
    plt.show()


if __name__ == "__main__":
    main()
