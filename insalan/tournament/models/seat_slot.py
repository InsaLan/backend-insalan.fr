from django.db import models
from django.utils.translation import gettext_lazy as _


class SeatSlot(models.Model):
    """
    Represents a single seat
    """

    tournament = models.ForeignKey(
        "EventTournament",
        null=False,
        blank=False,
        on_delete=models.CASCADE,
        verbose_name=_("Tournoi"),
    )

    seats = models.ManyToManyField( # type: ignore[var-annotated]
        "Seat",
        verbose_name=_("Place"),
    )

    def __str__(self) -> str:
        return f"SeatSlot {self.id} for {self.tournament.name}"

    class Meta:
        """Meta Options"""

        verbose_name = _("Slot")
        verbose_name_plural = _("Slots")
