from datetime import UTC, datetime
from typing import Annotated

from pydantic import AfterValidator

# The database stores naive UTC; API clients need the offset to show local time
UtcDatetime = Annotated[
    datetime, AfterValidator(lambda d: d if d.tzinfo else d.replace(tzinfo=UTC))
]
