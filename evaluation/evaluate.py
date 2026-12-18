import sys
from pathlib import Path

# ============================================================
# FIX PYTHON IMPORT PATH
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================
# IMPORTS
# ============================================================

import json
import re
from datetime import datetime

from src.agent.agent import graph
from langchain_core.messages import HumanMessage


# ============================================================
# FILE PATHS
# ============================================================

TEST_FILE = (
    PROJECT_ROOT
    / "evaluation"
    / "test_cases.json"
)

REPORT_FILE = (
    PROJECT_ROOT
    / "evaluation"
    / "evaluation_report.json"
)


# ============================================================
# TEXT NORMALIZATION
# ============================================================

def normalize_text(text):
    """
    Normalize text before comparing expected and actual
    answers.

    This handles:
    - Uppercase/lowercase differences
    - Normal spaces
    - Non-breaking spaces
    - Narrow non-breaking spaces
    - Multiple spaces
    - New lines
    """

    if text is None:
        return ""

    text = str(text)

    # Convert different Unicode spaces to normal spaces
    text = (
        text
        .replace("\u00A0", " ")
        .replace("\u202F", " ")
        .replace("\u2007", " ")
        .replace("\u2009", " ")
    )

    # Convert all whitespace sequences to one space
    text = re.sub(
        r"\s+",
        " ",
        text
    )

    # Remove spaces around common punctuation
    text = text.strip()

    # Case insensitive comparison
    text = text.lower()

    return text


# ============================================================
# CHECK ANSWER
# ============================================================

def answer_contains(
    actual_answer,
    expected_answer
):

    actual_normalized = normalize_text(
        actual_answer
    )

    expected_normalized = normalize_text(
        expected_answer
    )

    return (
        expected_normalized
        in actual_normalized
    )


# ============================================================
# RUN ONE TEST
# ============================================================

def run_test(test_case):

    question = test_case["question"]

    expected_route = (
        test_case["expected_route"]
    )

    expected_answer = (
        test_case["expected_answer_contains"]
    )

    print("\n" + "=" * 70)

    print("QUESTION:")
    print(question)

    print("\nEXPECTED ROUTE:")
    print(expected_route)

    print("\nEXPECTED ANSWER CONTAINS:")
    print(expected_answer)

    try:

        # ----------------------------------------------------
        # Run AI agent
        # ----------------------------------------------------

        result = graph.invoke(
            {
                "messages": [
                    HumanMessage(
                        content=question
                    )
                ]
            }
        )

        # ----------------------------------------------------
        # Get final answer
        # ----------------------------------------------------

        messages = result.get(
            "messages",
            []
        )

        if messages:

            answer = (
                messages[-1]
                .content
            )

        else:

            answer = ""

        # ----------------------------------------------------
        # Get route
        # ----------------------------------------------------

        actual_route = result.get(
            "tool_used",
            "UNKNOWN"
        )

        # ----------------------------------------------------
        # Check route
        # ----------------------------------------------------

        route_pass = (
            normalize_text(actual_route)
            ==
            normalize_text(expected_route)
        )

        # ----------------------------------------------------
        # Check answer
        # ----------------------------------------------------

        answer_pass = answer_contains(
            answer,
            expected_answer
        )

        # ----------------------------------------------------
        # Overall
        # ----------------------------------------------------

        overall_pass = (
            route_pass
            and answer_pass
        )

        # ----------------------------------------------------
        # Print
        # ----------------------------------------------------

        print("\nACTUAL ROUTE:")
        print(actual_route)

        print("\nAI ANSWER:")
        print(answer)

        print("\nROUTE TEST:")

        if route_pass:
            print("PASS")
        else:
            print("FAIL")

        print("\nANSWER TEST:")

        if answer_pass:
            print("PASS")
        else:
            print("FAIL")

        print("\nOVERALL:")

        if overall_pass:
            print("PASS")
        else:
            print("FAIL")

        return {
            "question": question,
            "expected_route": expected_route,
            "actual_route": actual_route,
            "expected_answer_contains": expected_answer,
            "answer": answer,
            "route_pass": route_pass,
            "answer_pass": answer_pass,
            "overall_pass": overall_pass
        }

    except Exception as e:

        print("\nERROR:")
        print(str(e))

        return {
            "question": question,
            "expected_route": expected_route,
            "actual_route": "ERROR",
            "expected_answer_contains": expected_answer,
            "answer": "",
            "route_pass": False,
            "answer_pass": False,
            "overall_pass": False,
            "error": str(e)
        }


# ============================================================
# MAIN
# ============================================================

def main():

    print("\n")

    print("=" * 70)
    print("ENTERPRISE AI KNOWLEDGE AGENT")
    print("EVALUATION SYSTEM")
    print("=" * 70)

    # --------------------------------------------------------
    # Check test file
    # --------------------------------------------------------

    if not TEST_FILE.exists():

        print("\nERROR:")
        print(
            f"Test file not found:\n{TEST_FILE}"
        )

        return

    # --------------------------------------------------------
    # Load test cases
    # --------------------------------------------------------

    try:

        with open(
            TEST_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            test_cases = json.load(file)

    except Exception as e:

        print("\nERROR loading test cases:")
        print(str(e))

        return

    # --------------------------------------------------------
    # Validate
    # --------------------------------------------------------

    if not test_cases:

        print("\nNo test cases found.")

        return

    print(
        f"\nLoaded {len(test_cases)} test cases."
    )

    # --------------------------------------------------------
    # Run all tests
    # --------------------------------------------------------

    results = []

    for index, test_case in enumerate(
        test_cases,
        start=1
    ):

        print("\n")

        print(
            f"RUNNING TEST "
            f"{index}/{len(test_cases)}"
        )

        result = run_test(
            test_case
        )

        results.append(
            result
        )

    # --------------------------------------------------------
    # Statistics
    # --------------------------------------------------------

    total_tests = len(results)

    route_passed = sum(
        1
        for result in results
        if result["route_pass"]
    )

    answer_passed = sum(
        1
        for result in results
        if result["answer_pass"]
    )

    overall_passed = sum(
        1
        for result in results
        if result["overall_pass"]
    )

    route_failed = (
        total_tests
        - route_passed
    )

    answer_failed = (
        total_tests
        - answer_passed
    )

    overall_failed = (
        total_tests
        - overall_passed
    )

    # --------------------------------------------------------
    # Accuracy
    # --------------------------------------------------------

    route_accuracy = (
        route_passed
        / total_tests
        * 100
    )

    answer_accuracy = (
        answer_passed
        / total_tests
        * 100
    )

    overall_accuracy = (
        overall_passed
        / total_tests
        * 100
    )

    # --------------------------------------------------------
    # Evaluation report
    # --------------------------------------------------------

    report = {

        "project":
            "Enterprise AI Knowledge Agent",

        "evaluation_time":
            datetime.now().isoformat(),

        "total_tests":
            total_tests,

        "tests_passed":
            overall_passed,

        "tests_failed":
            overall_failed,

        "route_passed":
            route_passed,

        "route_failed":
            route_failed,

        "answer_passed":
            answer_passed,

        "answer_failed":
            answer_failed,

        "route_accuracy":
            round(
                route_accuracy,
                2
            ),

        "answer_accuracy":
            round(
                answer_accuracy,
                2
            ),

        "overall_accuracy":
            round(
                overall_accuracy,
                2
            ),

        "results":
            results
    }

    # --------------------------------------------------------
    # Save report
    # --------------------------------------------------------

    try:

        with open(
            REPORT_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

    except Exception as e:

        print(
            "\nCould not save evaluation report:"
        )

        print(str(e))

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    print("\n")

    print("=" * 70)
    print("EVALUATION SUMMARY")
    print("=" * 70)

    print(
        f"\nTotal tests      : "
        f"{total_tests}"
    )

    print(
        f"Tests passed     : "
        f"{overall_passed}"
    )

    print(
        f"Tests failed     : "
        f"{overall_failed}"
    )

    print(
        f"\nRoute passed     : "
        f"{route_passed}/{total_tests}"
    )

    print(
        f"Answer passed    : "
        f"{answer_passed}/{total_tests}"
    )

    print(
        f"\nRoute accuracy   : "
        f"{route_accuracy:.2f}%"
    )

    print(
        f"Answer accuracy  : "
        f"{answer_accuracy:.2f}%"
    )

    print(
        f"Overall accuracy : "
        f"{overall_accuracy:.2f}%"
    )

    # --------------------------------------------------------
    # Failed tests
    # --------------------------------------------------------

    if overall_failed > 0:

        print("\n")

        print("=" * 70)
        print("FAILED TESTS")
        print("=" * 70)

        for index, result in enumerate(
            results,
            start=1
        ):

            if not result["overall_pass"]:

                print(
                    f"\nFailed Test {index}"
                )

                print(
                    "Question:"
                )

                print(
                    result["question"]
                )

                print(
                    "\nExpected answer:"
                )

                print(
                    result[
                        "expected_answer_contains"
                    ]
                )

                print(
                    "\nActual answer:"
                )

                print(
                    result["answer"]
                )

                print(
                    "\nExpected route:"
                )

                print(
                    result["expected_route"]
                )

                print(
                    "\nActual route:"
                )

                print(
                    result["actual_route"]
                )

    else:

        print("\n")

        print(
            "🎉 ALL TESTS PASSED!"
        )

    # --------------------------------------------------------
    # Report location
    # --------------------------------------------------------

    print("\n")

    print(
        "Evaluation report saved to:"
    )

    print(
        REPORT_FILE
    )

    print("\n")

    print("=" * 70)


# ============================================================
# START
# ============================================================

if __name__ == "__main__":

    main()