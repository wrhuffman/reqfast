import os
from typing import Optional, Union, Any, List, Dict
from datetime import datetime, timedelta
from pydantic import BaseModel
from pprint import pprint
import json
from uuid import UUID

from supabase import create_client, Client
from supabase.client import ClientOptions
from lib.basic_util import tic, toc
from config import (
    SUPABASE_ID,
    SUPABASE_SERVICE_ROLE_KEY,
    SUPABASE_URL,
)


class SupabaseClient:
    def __init__(self):
        supabase_id = SUPABASE_ID
        supabase_url = SUPABASE_URL
        supabase_key = SUPABASE_SERVICE_ROLE_KEY

        # self.supabase: Client = create_client(supabase_url, supabase_key)
        self.supabase: Client = create_client(
            supabase_url,
            supabase_key,
            options=ClientOptions(
                postgrest_client_timeout=5 * 60,
                # storage_client_timeout=10,
                # schema="public",
            ),
        )

    def _sql_escape(self, s: Any) -> str:
        """Helper method to escape SQL values."""
        if s is None:
            return "NULL"
        if isinstance(s, list):
            return f"ARRAY[{','.join(str(x) for x in s)}]"
        if isinstance(s, bool):
            return str(s).upper()
        if isinstance(s, (int, float)):
            return str(s)
        return f"'{str(s).replace(chr(39), chr(39)+chr(39))}'"

    def create_kid(self, profile_id: str, first_name: str, preferences: dict) -> dict:
        """
        Create a new kid entry linked to a profile.

        Args:
            profile_id: UUID string of the parent profile
            first_name: Kid's first name
            preferences: Dictionary of preferences

        Returns:
            The created kid record
        """
        try:
            response = (
                self.supabase.table("kids")
                .insert(
                    {
                        "profile_id": profile_id,
                        "first_name": first_name,
                        "preferences": preferences,
                    }
                )
                .execute()
            )

            if not response.data:
                print("No data returned from insert")
                return None

            return response.data[0]

        except Exception as e:
            print(f"Error creating kid: {str(e)}")
            print(f"Profile ID: {profile_id}")
            print(f"First Name: {first_name}")
            # Print first few characters of preferences to avoid overwhelming output
            print(f"Preferences preview: {str(preferences)[:100]}...")
            raise

    def get_kid_preferences(self, kid_id: str) -> Optional[dict]:
        """
        Fetch preferences for a kid given their ID.

        Args:
            kid_id: UUID string of the kid

        Returns:
            Dictionary of preferences if kid exists, None otherwise
        """
        try:
            response = (
                self.supabase.table("kids")
                .select("preferences")
                .eq("id", kid_id)
                .execute()
            )

            if not response.data:
                print(f"No kid found with ID: {kid_id}")
                return None

            return response.data[0]["preferences"]

        except Exception as e:
            print(f"Error fetching kid preferences: {str(e)}")
            print(f"Kid ID: {kid_id}")
            raise

    def get_kids_by_profile_id(self, profile_id: str) -> Optional[List[dict]]:
        """
        Fetch all kids associated with a profile ID.

        Args:
            profile_id: UUID string of the parent profile

        Returns:
            List of kid records if any exist, None otherwise
        """
        try:
            response = (
                self.supabase.table("kids")
                .select("*")
                .eq("profile_id", profile_id)
                .execute()
            )

            if not response.data:
                print(f"No kids found for profile ID: {profile_id}")
                return None

            return response.data

        except Exception as e:
            print(f"Error fetching kids for profile: {str(e)}")
            print(f"Profile ID: {profile_id}")
            raise
