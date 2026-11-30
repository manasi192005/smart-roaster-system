"""Calendar service for operating days and staffing rules.
Provides utilities to determine whether a brand/process works on a given date,
what the minimum staffing is, and handles precedence of overrides, public holidays
and operating calendar defaults.
"""

from datetime import date
from typing import Optional

from sqlalchemy.orm import Session

from app.db import models

class CalendarService:
    """Core calendar logic.

    Rule precedence (high -> low):
    1. CalendarOverride (explicit date rule)
    2. PublicHoliday (if applies to brand/process or globally)
    3. OperatingCalendar (weekly rule per brand/process)
    4. Default: Sundays off, working otherwise with minimum_staffing=1
    """

    def __init__(self, db: Session):
        self.db = db

    # --------------------- Helper queries ---------------------
    def _get_override(self, brand_id: int, process_id: int, target_date: date) -> Optional[models.CalendarOverride]:
        return (
            self.db.query(models.CalendarOverride)
            .filter(
                models.CalendarOverride.brand_id == brand_id,
                models.CalendarOverride.process_id == process_id,
                models.CalendarOverride.override_date == target_date,
            )
            .first()
        )

    def _get_holiday(self, brand_id: int, process_id: int, target_date: date) -> Optional[models.PublicHoliday]:
        return (
            self.db.query(models.PublicHoliday)
            .filter(
                models.PublicHoliday.holiday_date == target_date,
                ((models.PublicHoliday.brand_id == brand_id) | (models.PublicHoliday.brand_id.is_(None))),
                ((models.PublicHoliday.process_id == process_id) | (models.PublicHoliday.process_id.is_(None))),
            )
            .first()
        )

    def _get_operating_rule(self, brand_id: int, process_id: int, day_of_week: int) -> Optional[models.OperatingCalendar]:
        return (
            self.db.query(models.OperatingCalendar)
            .filter(
                models.OperatingCalendar.brand_id == brand_id,
                models.OperatingCalendar.process_id == process_id,
                models.OperatingCalendar.day_of_week == day_of_week,
            )
            .first()
        )

    # --------------------- Public API ---------------------
    def is_working_day(self, brand_id: int, process_id: int, target_date: date) -> bool:
        """Return True if the brand/process operates on *target_date*.
        Precedence: Override > Holiday > OperatingCalendar > Default.
        """
        # 1. Override
        ov = self._get_override(brand_id, process_id, target_date)
        if ov:
            return ov.is_working_day

        # 2. Public holiday (holidays are non‑working unless overridden)
        holiday = self._get_holiday(brand_id, process_id, target_date)
        if holiday:
            return False

        # 3. Operating calendar rule
        dow = target_date.weekday()  # Monday=0
        rule = self._get_operating_rule(brand_id, process_id, dow)
        if rule:
            return rule.is_working_day

        # 4. Default – Sundays off, others working
        return dow != 6

    def minimum_staffing(self, brand_id: int, process_id: int, target_date: date) -> int:
        """Determine minimum staffing for the given date.
        Uses the same precedence as *is_working_day*; if the day is non‑working, returns 0.
        """
        if not self.is_working_day(brand_id, process_id, target_date):
            return 0

        # Override may specify minimum staffing
        ov = self._get_override(brand_id, process_id, target_date)
        if ov and getattr(ov, "minimum_staffing", None) is not None:
            return ov.minimum_staffing

        # Holiday does not define staffing – fall back to rule/default
        dow = target_date.weekday()
        rule = self._get_operating_rule(brand_id, process_id, dow)
        if rule and rule.minimum_staffing is not None:
            return rule.minimum_staffing

        # Default staffing
        return 1
