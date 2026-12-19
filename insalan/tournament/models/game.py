from __future__ import annotations

from typing import TYPE_CHECKING, Type

from django.db import models
from django.db.models import JSONField
from django.core.validators import (
    MinValueValidator,
    MinLengthValidator,
)
from django.utils.translation import gettext_lazy as _

from .name_validator import NameValidator, get_choices, get_validator
from .game_processor import (
    GameProcessor,
    get_processor_choices,
    get_processor,
)
from .tournament import BaseTournament

if TYPE_CHECKING:
    from django.db.models.manager import RelatedManager # type: ignore[attr-defined]


class Game(models.Model):
    """
    A Game is the representation of a Game that is being played at InsaLan
    """

    basetournament_set: RelatedManager[BaseTournament]

    class Meta:
        """Meta options"""

        verbose_name = _("Jeu")
        verbose_name_plural = _("Jeux")
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["short_name"]),
        ]

    name = models.CharField(
        verbose_name=_("Nom du jeu"),
        validators=[MinLengthValidator(2)],
        max_length=40,
        null=False,
    )
    short_name = models.CharField(
        verbose_name=_("Nom raccourci du jeu"),
        validators=[MinLengthValidator(2)],
        max_length=10,
        null=False,
        blank=False,
    )
    players_per_team = models.IntegerField(
        verbose_name=_("Nombre de joueurs par équipe"),
        null=False,
        validators=[MinValueValidator(1)],
        default=1
    )
    substitute_players_per_team = models.IntegerField(
        verbose_name=_("Nombre de remplaçants par équipe"),
        null=False,
        validators=[MinValueValidator(0)],
        default=0
    )
    team_per_match = models.IntegerField(
        verbose_name=_("Nombre maximum d'équipes par match"),
        validators=[MinValueValidator(2)],
        default=2
    )
    validators = models.CharField(
        verbose_name=_("Validateurs de pseudo"),
        max_length=42,
        null=False,
        blank=False,
        default=get_choices()[0][0],
        choices=get_choices(),
    )
    game_processor = models.CharField(
        verbose_name=_("Récupération des matchs"),
        max_length=42,
        null=False,
        blank=False,
        default=get_processor_choices()[0][0],
        choices=get_processor_choices(),
    )
    games_parameters = JSONField(
        verbose_name=_("Paramètres du jeu"),
        blank=True,
        null=True,
        default=dict,
        help_text=_("Paramètres JSON pour la configuration des API (ex: map pour LoL)"),
    )

    def __str__(self) -> str:
        """Format this Game to a str"""
        return f"{self.name} ({self.short_name})"

    def get_name(self) -> str:
        """Return the name of the game"""
        return self.name

    def get_short_name(self) -> str:
        """Return the short name of the game"""
        return self.short_name

    def get_players_per_team(self) -> int:
        """Return the number of players per team"""
        return self.players_per_team

    def get_substitute_players_per_team(self) -> int:
        """Return the number of substitute players per team"""
        return self.substitute_players_per_team

    def get_team_per_match(self) -> int:
        """Return the maximum number of teams in a match"""
        return self.team_per_match

    def get_name_validator(self) -> Type[NameValidator] | None:
        """Return the validators of the game."""
        return get_validator(self.validators)

    def get_game_processor(self) -> Type[GameProcessor] | None:
        """Return the game processor of the game."""
        return get_processor(self.game_processor)
