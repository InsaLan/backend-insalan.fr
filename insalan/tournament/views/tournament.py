from collections import OrderedDict
from typing import Any

from django.core.exceptions import PermissionDenied
from django.utils.translation import gettext_lazy as _

from rest_framework import generics, permissions, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.authentication import SessionAuthentication

from drf_yasg.utils import swagger_auto_schema  # type: ignore[import-untyped]
from drf_yasg import openapi  # type: ignore[import-untyped]

from insalan.tickets.models import Ticket
from insalan.user.models import User
from insalan.tournament import serializers
from insalan.tournament.serializers import ManagerSerializer, PlayerSerializer

from ..models import (
    Player,
    Manager,
    Substitute,
    Event,
    BaseTournament,
    EventTournament,
    PrivateTournament,
    Team,
    GroupMatch,
    KnockoutMatch,
    SwissMatch,
)
from ..models.game_processor import get_processor
from .permissions import ReadOnly


# pylint: disable-next=unsubscriptable-object
class PrivateTournamentList(generics.ListAPIView[PrivateTournament]):
    """List all known private tournaments that are running"""

    pagination_class = None
    queryset = PrivateTournament.objects.filter(running=True).order_by("id")
    serializer_class = serializers.PrivateTournamentSerializer
    permission_classes = [permissions.IsAdminUser | ReadOnly]

# pylint: disable-next=unsubscriptable-object
class PrivateTournamentDetails(generics.RetrieveAPIView[PrivateTournament]):
    """Details about a private tournament"""

    queryset = PrivateTournament.objects.all().order_by("id")
    serializer_class = serializers.PrivateTournamentSerializer
    permission_classes = [permissions.IsAdminUser | ReadOnly]

# pylint: disable-next=unsubscriptable-object
class TournamentList(generics.ListCreateAPIView[EventTournament]):
    """List all known tournaments"""

    pagination_class = None
    queryset = EventTournament.objects.all().order_by("id")
    serializer_class = serializers.EventTournamentSerializer
    permission_classes = [permissions.IsAdminUser | ReadOnly]

    # The decorator is missing types stubs.
    @swagger_auto_schema(  # type: ignore[untyped-decorator]
        responses={
            201: serializer_class,
            400: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "err": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description=_("Données invalides")
                    )
                }
            ),
            403: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "err": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description=_("Vous n'êtes pas autorisé à créer un tournoi")
                    )
                }
            )
        }
    )
    def post(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Create a tournament"""
        return super().post(request, *args, **kwargs)


# pylint: disable-next=unsubscriptable-object
class TournamentDetails(generics.RetrieveUpdateDestroyAPIView[EventTournament]):
    """Details about a tournament"""

    queryset = EventTournament.objects.all().order_by("id")
    serializer_class = serializers.EventTournamentSerializer
    permission_classes = [permissions.IsAdminUser | ReadOnly]

    # The decorator is missing types stubs.
    @swagger_auto_schema(  # type: ignore[untyped-decorator]
        responses={
            200: serializer_class,
            404: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "err": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description=_("Tournoi introuvable")
                    )
                }
            )
        }
    )
    def get(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Get a tournament"""
        return super().get(request, *args, **kwargs)

    # The decorator is missing types stubs.
    @swagger_auto_schema(  # type: ignore[untyped-decorator]
        responses={
            200: serializer_class,
            400: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "err": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description=_("Données invalides")
                    )
                }
            ),
            403: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "err": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description=_("Vous n'êtes pas autorisé à modifier un tournoi")
                    )
                }
            ),
            404: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "err": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description=_("Tournoi introuvable")
                    )
                }
            )
        }
    )
    def patch(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Patch a tournament"""
        return super().patch(request, *args, **kwargs)

    # The decorator is missing types stubs.
    @swagger_auto_schema(  # type: ignore[untyped-decorator]
        responses={
            204: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "err": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description=_("Tournoi supprimé")
                    )
                }
            ),
            403: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "err": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description=_("Vous n'êtes pas autorisé à supprimer un tournoi")
                    )
                }
            ),
            404: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "err": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description=_("Tournoi introuvable")
                    )
                }
            )
        }
    )
    def delete(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Delete a tournament"""
        return super().delete(request, *args, **kwargs)

    # The decorator is missing types stubs.
    @swagger_auto_schema(  # type: ignore[untyped-decorator]
        responses={
            200: serializer_class,
            400: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "err": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description=_("Données invalides")
                    )
                }
            ),
            403: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "err": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description=_("Vous n'êtes pas autorisé à modifier un tournoi")
                    )
                }
            ),
            404: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "err": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description=_("Tournoi introuvable")
                    )
                }
            )
        }
    )
    def put(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Put a tournament"""
        return super().put(request, *args, **kwargs)


# pylint: disable-next=unsubscriptable-object
class TournamentDetailsFull(generics.RetrieveAPIView[EventTournament]):
    """Details about a tournament, with full dereferencing of data"""
    serializer_class = serializers.FullDerefEventTournamentSerializer
    queryset = EventTournament.objects.all().prefetch_related(
        "event__seat_set",
        "game",
        "teams",
        "group_set__groupmatch_set",
        "bracket_set__knockoutmatch_set",
        "swissround_set__swissmatch_set",
        "seatslot_set__seats",
    )

    def get(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        tourney = self.get_object()
        tourney_serialized = self.get_serializer(tourney).data

        if not tourney_serialized["is_announced"]:
            return Response(tourney_serialized, status=status.HTTP_200_OK)

        is_staff = request.user.is_staff

        user_player = None
        user_substitue = None
        if request.user.is_authenticated:
            try:
                user_player = Player.objects.get(user=request.user, team__tournament=tourney)
            except Player.DoesNotExist:
                try:
                    user_substitue = Substitute.objects.get(user=request.user,
                                                            team__tournament=tourney)
                except Substitute.DoesNotExist:
                    pass

        for team in tourney_serialized["teams"]:
            can_see_payment_status: bool = (
                is_staff or
                user_player is not None and user_player.id in [x["id"] for x in team["players"]] or
                request.user.username in list(team["managers"]) or
                user_substitue is not None and
                user_substitue.id in [x["id"] for x in team["substitutes"]]
            )

            # remove payment status if not allowed
            for player in team["players"]:
                if not can_see_payment_status:
                    player["payment_status"] = None
                    del player["id"]

            for substitute in team["substitutes"]:
                if not can_see_payment_status:
                    substitute["payment_status"] = None
                    del substitute["id"]

            if not is_staff:
                del team["seed"]

        return Response(tourney_serialized, status=status.HTTP_200_OK)


class TournamentMe(generics.RetrieveAPIView[Any]):  # pylint: disable=unsubscriptable-object
    """
    Details on tournament of a logged user
    This endpoint does many requests to the database and should be used wisely
    """
    authentication_classes =  [SessionAuthentication]
    permission_classes = [permissions.IsAuthenticated & ReadOnly]
    serializer_class = serializers.PlayerSerializer
    pagination_class = None

    # The decorator is missing types stubs.
    @swagger_auto_schema(  # type: ignore[untyped-decorator]
        responses={
            200: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "player": openapi.Schema(
                        type=openapi.TYPE_ARRAY,
                        items=openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            properties={
                                "id": openapi.Schema(type=openapi.TYPE_INTEGER),
                                "name_in_game": openapi.Schema(type=openapi.TYPE_STRING),
                                "team": openapi.Schema(
                                    type=openapi.TYPE_OBJECT,
                                    properties={
                                        "id": openapi.Schema(type=openapi.TYPE_INTEGER),
                                        "name": openapi.Schema(type=openapi.TYPE_STRING),
                                        "tournament": openapi.Schema(
                                            type=openapi.TYPE_OBJECT,
                                            properties={
                                                "id": openapi.Schema(type=openapi.TYPE_INTEGER),
                                                "name": openapi.Schema(type=openapi.TYPE_STRING),
                                                "event": openapi.Schema(
                                                    type=openapi.TYPE_OBJECT,
                                                    properties={
                                                        "id": openapi.Schema(
                                                            type=openapi.TYPE_INTEGER,
                                                        ),
                                                        "name": openapi.Schema(
                                                            type=openapi.TYPE_STRING,
                                                        )
                                                    }
                                                )
                                            }
                                        )
                                    }
                                ),
                                "ticket": openapi.Schema(type=openapi.TYPE_STRING)
                            }
                        )
                    ),
                    "manager": openapi.Schema(
                        type=openapi.TYPE_ARRAY,
                        items=openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            properties={
                                "id": openapi.Schema(type=openapi.TYPE_INTEGER),
                                "team": openapi.Schema(
                                    type=openapi.TYPE_OBJECT,
                                    properties={
                                        "id": openapi.Schema(type=openapi.TYPE_INTEGER),
                                        "name": openapi.Schema(type=openapi.TYPE_STRING),
                                        "tournament": openapi.Schema(
                                            type=openapi.TYPE_OBJECT,
                                            properties={
                                                "id": openapi.Schema(type=openapi.TYPE_INTEGER),
                                                "name": openapi.Schema(type=openapi.TYPE_STRING),
                                                "event": openapi.Schema(
                                                    type=openapi.TYPE_OBJECT,
                                                    properties={
                                                        "id": openapi.Schema(
                                                            type=openapi.TYPE_INTEGER,
                                                        ),
                                                        "name": openapi.Schema(
                                                            type=openapi.TYPE_STRING,
                                                        )
                                                    }
                                                )
                                            }
                                        )
                                    }
                                ),
                                "ticket": openapi.Schema(type=openapi.TYPE_STRING)
                            }
                        )
                    ),
                    "substitute": openapi.Schema(
                        type=openapi.TYPE_ARRAY,
                        items=openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            properties={
                                "id": openapi.Schema(type=openapi.TYPE_INTEGER),
                                "name_in_game": openapi.Schema(type=openapi.TYPE_STRING),
                                "team": openapi.Schema(
                                    type=openapi.TYPE_OBJECT,
                                    properties={
                                        "id": openapi.Schema(type=openapi.TYPE_INTEGER),
                                        "name": openapi.Schema(type=openapi.TYPE_STRING),
                                        "tournament": openapi.Schema(
                                            type=openapi.TYPE_OBJECT,
                                            properties={
                                                "id": openapi.Schema(type=openapi.TYPE_INTEGER),
                                                "name": openapi.Schema(type=openapi.TYPE_STRING),
                                                "event": openapi.Schema(
                                                    type=openapi.TYPE_OBJECT,
                                                    properties={
                                                        "id": openapi.Schema(
                                                            type=openapi.TYPE_INTEGER,
                                                        ),
                                                        "name": openapi.Schema(
                                                            type=openapi.TYPE_STRING,
                                                        ),
                                                    }
                                                )
                                            }
                                        )
                                    }
                                ),
                                "ticket": openapi.Schema(type=openapi.TYPE_STRING)
                            }
                        )
                    ),
                    "ongoing_match": openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        properties={
                            "id": openapi.Schema(type=openapi.TYPE_INTEGER),
                            "match_type": openapi.Schema(
                                type=openapi.TYPE_OBJECT,
                                properties={
                                    "type": openapi.Schema(type=openapi.TYPE_STRING),
                                    "id": openapi.Schema(type=openapi.TYPE_INTEGER)
                                }
                            ),
                            "teams": openapi.Schema(
                                type=openapi.TYPE_OBJECT,
                                additional_properties=openapi.Schema(type=openapi.TYPE_STRING)
                            )
                        }
                    )
                }
            ),
            403: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "err": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description=_("Vous n'êtes pas autorisé à accéder à ces informations")
                    )
                }
            )
        }
    )
    def get(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """
        GET handler
        """
        assert isinstance(request.user, User), 'User must be authenticated to access this route.'
        user: User = request.user
        ongoing_matchs = []

        if user is None:
            raise PermissionDenied()

        # retrieve registration as Player
        players_query = Player.objects.filter(user=user)

        # serialize current ongoing match
        for player_obj in players_query:
            ongoing_matchs += player_obj.get_ongoing_match()

        if len(ongoing_matchs) > 0:
            if isinstance(ongoing_matchs[0], GroupMatch):
                ongoing_match = serializers.GroupMatchSerializer(
                    ongoing_matchs[0],
                    context={"request": request},
                ).data
                ongoing_match["match_type"] = {"type": "group", "id": ongoing_match["group"]}
                del ongoing_match["group"]

            if isinstance(ongoing_matchs[0], KnockoutMatch):
                ongoing_match = serializers.KnockoutMatchSerializer(
                    ongoing_matchs[0],
                    context={"request": request},
                ).data
                ongoing_match["match_type"] = {"type": "bracket", "id": ongoing_match["bracket"]}
                del ongoing_match["bracket"]

            if isinstance(ongoing_matchs[0], SwissMatch):
                ongoing_match = serializers.SwissMatchSerializer(
                    ongoing_matchs[0],
                    context={"request": request},
                ).data
                ongoing_match["match_type"] = {"type": "swiss", "id": ongoing_match["swiss"]}
                del ongoing_match["swiss"]

            del ongoing_match["score"]
            del ongoing_match["times"]
            del ongoing_match["status"]

            # Add game info to ongoing_match
            ongoing_match["game"] = serializers.GameSerializer(
                ongoing_matchs[0].get_tournament().get_game(),
                context={"request": request},
            ).data

            team_list = {}
            for team in ongoing_match["teams"]:
                team_list[str(team)] = Team.objects.get(pk=team).get_name()

            ongoing_match["teams"] = team_list
        else:
            ongoing_match = None

        # serialize registration as Player
        players: list[OrderedDict[str, Any]] = PlayerSerializer(  # type: ignore[assignment]
            players_query,
            context={"request": request},
            many=True,
        ).data
        for player in players:
            # dereference team
            player["team"] = serializers.TeamSerializer(
                Team.objects.get(id=player["team"]), context={"request": request}
            ).data
            # dereference tournament
            tournament = BaseTournament.objects.get(id=player["team"]["tournament"])
            if isinstance(tournament, EventTournament):
                player["team"]["tournament"] = serializers.EventTournamentSerializer(
                    tournament,
                    context={"request": request},
                ).data
                player["team"]["tournament"]["event"] = serializers.EventSerializer(
                    Event.objects.get(id=player["team"]["tournament"]["event"]),
                    context={"request": request},
                ).data
            elif isinstance(tournament, PrivateTournament):
                player["team"]["tournament"] = serializers.BaseTournamentSerializer(
                    tournament,
                    context={"request": request},
                ).data
            player["ticket"] = Ticket.objects.get(
                id=player["ticket"],
            ).token if player["ticket"] is not None else None

        # retrieve registration as Manager
        managers_query = Manager.objects.filter(user=user)
        # serialize it
        managers = ManagerSerializer(
            managers_query,
            context={"request": request},
            many=True,
        ).data
        for manager in managers:
            # dereference team
            manager["team"] = serializers.TeamSerializer(
                Team.objects.get(id=manager["team"]), context={"request": request}
            ).data
            # dereference tournament
            tournament = BaseTournament.objects.get(id=manager["team"]["tournament"])
            if isinstance(tournament, EventTournament):
                manager["team"]["tournament"] = serializers.EventTournamentSerializer(
                    tournament,
                    context={"request": request},
                ).data
                manager["team"]["tournament"]["event"] = serializers.EventSerializer(
                    Event.objects.get(id=manager["team"]["tournament"]["event"]),
                    context={"request": request},
                ).data
            elif isinstance(tournament, PrivateTournament):
                manager["team"]["tournament"] = serializers.BaseTournamentSerializer(
                    tournament,
                    context={"request": request},
                ).data
            manager["ticket"] = Ticket.objects.get(
                id=manager["ticket"],
            ).token if manager["ticket"] is not None else None

        # retrieve registration as Substitute
        substitutes_query = Substitute.objects.filter(user=user)
        # serialize it
        substitutes = serializers.SubstituteSerializer(
            substitutes_query,
            context={"request": request},
            many=True,
        ).data
        for substitute in substitutes:
            # dereference team
            substitute["team"] = serializers.TeamSerializer(
                Team.objects.get(id=substitute["team"]), context={"request": request}
            ).data
            # dereference tournament
            tournament = BaseTournament.objects.get(id=substitute["team"]["tournament"])
            if isinstance(tournament, EventTournament):
                substitute["team"]["tournament"] = serializers.EventTournamentSerializer(
                    tournament,
                    context={"request": request},
                ).data
                substitute["team"]["tournament"]["event"] = serializers.EventSerializer(
                    Event.objects.get(id=substitute["team"]["tournament"]["event"]),
                    context={"request": request},
                ).data
            elif isinstance(tournament, PrivateTournament):
                # dereference tournament
                substitute["team"]["tournament"] = serializers.BaseTournamentSerializer(
                    tournament,
                    context={"request": request},
                ).data
            substitute["ticket"] = Ticket.objects.get(
                id=substitute["ticket"],
            ).token if substitute["ticket"] is not None else None

        return Response({
            "player": players,
            "manager": managers,
            "substitute": substitutes,
            "ongoing_match": ongoing_match,
        }, status=status.HTTP_200_OK)


class TournamentResult(generics.GenericAPIView[EventTournament]):  # pylint: disable=unsubscriptable-object
    """Process match result from external API callback for any match in a tournament"""

    queryset = EventTournament.objects.all().order_by("id")
    serializer_class = serializers.EventTournamentSerializer
    permission_classes = [permissions.AllowAny]  # Allow external API callbacks

    # The decorator is missing types stubs.
    @swagger_auto_schema(  # type: ignore[untyped-decorator]
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            description=_("Payload from external API callback")
        ),
        responses={
            200: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "status": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description=_("Status message")
                    )
                }
            ),
            404: openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "err": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description=_("Tournament or match not found")
                    )
                }
            ),
        },
    )
    def post(self, request: Request, pk: int) -> Response:
        """Process the result payload from an external API
        
        This endpoint is called by external APIs (like Riot Games) with match results.
        It finds the appropriate match and processes the result using the game processor.
        """
        try:
            tournament = BaseTournament.objects.get(id=pk)
        except BaseTournament.DoesNotExist:
            return Response(
                {"err": _("Tournoi introuvable")},
                status=status.HTTP_404_NOT_FOUND
            )

        # Get the game processor for this tournament
        game = tournament.game
        processor_class = get_processor(game.game_processor)

        if processor_class is None:
            return Response(
                {"err": _("Aucun processeur de jeu configuré")},
                status=status.HTTP_400_BAD_REQUEST
            )

        payload = request.data

        # Extract the short code from payload to find the match
        short_code = payload.get("shortCode")

        if not short_code:
            return Response(
                {"err": _("Code de tournoi manquant dans le payload")},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Find the match with this tournament code in its api_data
        # Check all match types: GroupMatch, KnockoutMatch, SwissMatch
        match: GroupMatch | KnockoutMatch | SwissMatch | None = None

        # Search in group matches
        for group_match in GroupMatch.objects.filter(group__tournament=tournament):
            pregame_codes = group_match.api_data.get("pregame", []) if group_match.api_data else []
            if short_code in pregame_codes:
                match = group_match
                break

        # Search in bracket matches
        if match is None:
            for knockout_match in KnockoutMatch.objects.filter(bracket__tournament=tournament):
                if knockout_match.api_data:
                    pregame_codes = knockout_match.api_data.get("pregame", [])
                else:
                    pregame_codes = []
                if short_code in pregame_codes:
                    match = knockout_match
                    break

        # Search in swiss matches
        if match is None:
            for swiss_match in SwissMatch.objects.filter(swiss__tournament=tournament):
                if swiss_match.api_data:
                    pregame_codes = swiss_match.api_data.get("pregame", [])
                else:
                    pregame_codes = []
                if short_code in pregame_codes:
                    match = swiss_match
                    break

        if match is None:
            return Response(
                {"err": _("Aucun match trouvé avec ce code de tournoi")},
                status=status.HTTP_404_NOT_FOUND
            )

        # Process the result using the game processor
        result_data = processor_class.process_result_match(match, payload)

        if result_data is not None:
            match.api_data = result_data
            match.save(update_fields=["api_data"])

            return Response(
                {"status": _("Résultat traité avec succès")},
                status=status.HTTP_200_OK
            )

        return Response(
            {"err": _("Échec du traitement du résultat")},
            status=status.HTTP_400_BAD_REQUEST
        )
