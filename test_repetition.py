# Run with: pytest

import qsharp

qsharp.init(project_root=".")


def test_setup_works():
    # Check that Q# loaded correctly.
    assert qsharp.eval("1 + 1") == 2


# Run the circuit once.
def run_code(distance, bit, error_index=-1):
    bit_value = str(bit).lower()
    operation = (
        f"Repetition.RunRound({distance}, {bit_value}, {error_index})"
    )
    return qsharp.run(operation, shots=1)[0]


# Check that zero is encoded correctly.
def test_encoded_zero():
    code, reference = run_code(3, False)

    assert code == [qsharp.Result.Zero] * 5
    assert reference == qsharp.Result.Zero


# Check that one is encoded correctly.y
def test_encoded_one():
    code, reference = run_code(3, True)

    expected = [
        qsharp.Result.One,
        qsharp.Result.Zero,
        qsharp.Result.One,
        qsharp.Result.Zero,
        qsharp.Result.One,
    ]

    assert code == expected
    assert reference == qsharp.Result.One


# Check an error on the middle data qubit.
def test_middle_bit_flip():
    code, reference = run_code(3, False, 1)

    expected = [
        qsharp.Result.Zero,
        qsharp.Result.One,
        qsharp.Result.One,
        qsharp.Result.One,
        qsharp.Result.Zero,
    ]

    assert code == expected
    assert reference == qsharp.Result.Zero


# Check an error on the first data qubit.
def test_end_bit_flip():
    code, reference = run_code(3, False, 0)

    expected = [
        qsharp.Result.One,
        qsharp.Result.One,
        qsharp.Result.Zero,
        qsharp.Result.Zero,
        qsharp.Result.Zero,
    ]

    assert code == expected
    assert reference == qsharp.Result.Zero


# Check that distance eight uses fifteen code qubits.
def test_distance_eight():
    code, _ = run_code(8, False)

    assert len(code) == 15