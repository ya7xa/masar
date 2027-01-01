"""Import every model module so Base.metadata knows all tables (Alembic, tests)."""

from app.modules.audit import models as audit  # noqa: F401
from app.modules.content import models as content  # noqa: F401
from app.modules.identity import models as identity  # noqa: F401
from app.modules.plans import models as plans  # noqa: F401
from app.modules.reference import models as reference  # noqa: F401
from app.modules.reminders import models as reminders  # noqa: F401
from app.modules.search import models as search  # noqa: F401
