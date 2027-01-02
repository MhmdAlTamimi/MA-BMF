"""Compare trust-weighted evidence with and without the soft bonus. Everything else is as in the main experiment."""
from src.resolution.trust import weigh_with_trust
from src.datasets.stock_flight.scenarios import datasets
from src.resolution.revision import conditions, daily, evidence, resolve, soft, speeds
from .evaluation import check, differences, real_changes, score, write

TRUST, BOTH = "Evidence + trust", "Evidence + trust + soft"
COMPARED = {"bonus": (BOTH, TRUST), "trust": (BOTH, "Evidence + soft")}  # what each comparison adds


def trust_conditions(days):
    """Return the versions that each condition accepts. The first two come from the main experiment."""
    without_trust = conditions(days)
    weights = list(weigh_with_trust(days))
    of_property, of_item = speeds(days)

    def chance(item):
        return of_item.get(item, of_property.get(item[1]))

    return {
        "Evidence only": without_trust["Evidence only"],
        "Evidence + soft": without_trust["Soft individual"],
        TRUST: resolve(weights, evidence, chance),
        BOTH: resolve(weights, soft, chance),
    }


def main():
    rows = []
    for name, days, truths in datasets():
        answers = {condition: daily(versions, len(days)) for condition, versions in trust_conditions(days).items()}
        rights = {condition: check(stored, truths) for condition, stored in answers.items()}
        scores = {x["condition"]: x for x in score(rights, real_changes(truths), baseline=TRUST)}
        row = {"dataset": name, "answers": scores[BOTH]["answers"]}
        row |= {condition: x["accuracy"] for condition, x in scores.items()}
        for added, x in zip(COMPARED, differences(rights, COMPARED.values())):
            row |= {f"adding {added}": x["difference"], f"{added} low": x["low"], f"{added} high": x["high"]}
        # How the bonus changes the answers with trust.
        row |= {"changed": sum(answers[BOTH][t].get(item) != answers[TRUST][t].get(item) for t, item in rights[BOTH]),
                "prevented": scores[BOTH]["prevented"], "lost": scores[BOTH]["lost"],
                "more right": scores[BOTH]["right"] - scores[TRUST]["right"]}
        rows.append(row)
        print(f"{name}:", ", ".join(f"{condition} {x['accuracy']:.2f}%" for condition, x in scores.items()) + ".",
              f"With trust, the bonus changes {row['changed']} answers: {row['prevented']} errors prevented,",
              f"{row['lost']} right answers lost.")
    write("trust", rows)


if __name__ == "__main__":
    main()
