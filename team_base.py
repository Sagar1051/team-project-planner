class TeamBase:
    """
    Base interface implementation for API's to manage teams.
    NOTE: team_base.py was not part of the provided files. This interface was
    reconstructed from the problem statement ("Managing teams") - see README.
    """

    # create a team
    def create_team(self, request: str) -> str:
        """
        :param request: {
          "name" : "<team_name>",
          "description" : "<some description>",
          "admin": "<id of a user account>"
        }
        :return: {"id" : "<team_id>"}

        Constraint:
            * Team name must be unique
            * Name can be max 64 characters
            * Description can be max 128 characters
        """
        pass

    # list all teams
    def list_teams(self) -> str:
        """
        :return: [
          {
            "name" : "<team_name>",
            "description" : "<some description>",
            "creation_time" : "<some date:time format>",
            "admin": "<id of a user account>"
          }
        ]
        """
        pass

    # describe team
    def describe_team(self, request: str) -> str:
        """
        :param request: {"id" : "<team_id>"}
        :return: {
          "name" : "<team_name>",
          "description" : "<some description>",
          "creation_time" : "<some date:time format>",
          "admin": "<id of a user account>"
        }
        """
        pass

    # update team
    def update_team(self, request: str) -> str:
        """
        :param request: {
          "id" : "<team_id>",
          "team" : {
            "name" : "<team_name>",
            "description" : "<team_description>",
            "admin": "<id of a user account>"
          }
        }

        Constraint:
            * Team name must be unique
            * Name can be max 64 characters
            * Description can be max 128 characters
        """
        pass

    # add users to team
    def add_users_to_team(self, request: str):
        """
        :param request: {
          "id" : "<team_id>",
          "users" : ["user_id 1", "user_id2"]
        }

        Constraint:
        * Cap the max users at 50
        """
        pass

    # remove users from team
    def remove_users_from_team(self, request: str):
        """
        :param request: {
          "id" : "<team_id>",
          "users" : ["user_id 1", "user_id2"]
        }

        Constraint:
        * Cap the max users at 50
        """
        pass

    # list users of a team
    def list_team_users(self, request: str):
        """
        :param request: {"id" : "<team_id>"}
        :return: [
          {
            "id" : "<user_id>",
            "name" : "<user_name>",
            "display_name" : "<display name>"
          }
        ]
        """
        pass
