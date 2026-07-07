import math
from typing import Any

from rucio.client import Client


MAX_SUBMITTED = 400000
TRANSFER_PERCENTAGE_ATTRIBUTE = 'transfer_limit_percent' # transfer limit as a percent
TRANSFER_LIMIT_ATTRIBUTE = 'transfer_limit' # transfer limit as a number 


client = Client()


def get_rse_attributes(rse: str) -> dict[str, Any]:
    """
    Gets an RSEs transfer limit attributes
    """
    attributes = client.list_rse_attributes(rse)

    limits = { TRANSFER_PERCENTAGE_ATTRIBUTE: -1, TRANSFER_LIMIT_ATTRIBUTE: -1 }

    for k, v in attributes.items():
        if k in [TRANSFER_PERCENTAGE_ATTRIBUTE, TRANSFER_LIMIT_ATTRIBUTE]:
            limits[k] = v

    return limits


def list_rses_attributes() -> dict[str, Any]:
    """
    Gets all RSEs and the relevant transfer limit attributes
    """
    rses = client.list_rses()
    rse_attrs = {rse['rse']: get_rse_attributes(rse['rse']) for rse in rses}

    return rse_attrs


def apply_limits(limits: dict[float]) -> None:
    """
    Applies calculated limits
    """
    for rse, limit in limits.items():
        client.set_transfer_limit(rse_expression=rse,
                                  max_transfers=limit)


def main():
    rse_attrs = list_rses_attributes()

    limits = {}
    no_limit_rses = 0
    remaining_limit = MAX_SUBMITTED
    for rse, attrs in rse_attrs.items():
        if float(attrs[TRANSFER_PERCENTAGE_ATTRIBUTE]) >= 0:
            limit = float(attrs[TRANSFER_PERCENTAGE_ATTRIBUTE]) * MAX_SUBMITTED
        else:
            limit = float(attrs[TRANSFER_LIMIT_ATTRIBUTE])
        limits[rse] = math.floor(limit)

        if limit < 0:
            no_limit_rses += 1
        else:
            remaining_limit -= limit

    unset_limit = math.floor(remaining_limit / no_limit_rses)

    for rse, limit in limits.items():
        if limit < 0:
            limits[rse] = int(unset_limit)

    print(limits)
    print(sum(limits.values()))


if __name__ == "__main__":
    main()
