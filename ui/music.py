"""Background music controller backed by a JSON data file."""
import pygame
import json
import os
from config.game_settings import game_settings


class Music:
    def __init__(self, auto_play_menu: bool = True) -> None:
        pygame.mixer.init()
        self.music = pygame.mixer.music
        self.current_track = None
        self.current_levl = None
        
        with open("data/music_data.json", "r") as f:
            self.music_data = json.load(f)

        
        if auto_play_menu:
            self.play_menu_music()

    def music_find(self, category: str, track_index: int = 0) -> None:
        """Load and play a track by category key and optional index.

        Args:
            category: key in music_data.json
            track_index: Index in the category track list
        """
        if track_index >= len(self.music_data[category]): track_index = 0
            
        trackInfo = self.music_data[category][track_index]
        file_path = trackInfo["file"]

        if self.current_track: self.music.stop()
        
        self.music.load(file_path)
        base_volume = trackInfo.get("volume", 0.7)
        final_volume = base_volume*game_settings.get_music_volume()
        self.music.set_volume( final_volume)
        
        # Loop indefinitely if "loop" is true in the track info, otherwise play once
        if trackInfo.get("loop", True):
            # -1 means loop infinitely in pygame
            self.music.play(-1) 
        else:
            self.music.play()
            
        self.current_track = file_path


    def play_level_music(self, level: int) -> None:
        """Switch to the music track for the given level number.

        No-op when the requested track is already playing.

        Args:
            level: Level index (0-based).
        """

        levelKey = f"level{level}"
        if levelKey != self.current_levl:
            self.music_find(levelKey)

            self.current_levl = levelKey

    def play_menu_music(self) -> None:
        """ Switch to the main menu music track."""
        if self.current_levl != "menu":
            self.music_find("menu")
            self.current_levl = "menu"

    def play_game_over_music(self) -> None:
        """ Switch to the game-over music track."""
        if self.current_levl != "game_over":
            self.music_find("game_over" )    
            self.current_levl = "game_over"

    def stop_music(self) -> None:
        """Stop music playback entierly and reset track state"""
        self.music.stop()

        self.current_track = None
        self.current_levl = None

    def pause_music(self) -> None:
        """pause current track"""
        self.music.pause()

    def unpause_music(self) -> None:
        """Resume a paused track"""
        self.music.unpause()

    def set_volume(self, volume: float) -> None:
        """Set the playback volume

        Args:
            volume: Volume level
        """
        self.music.set_volume(max(0.0, min(1.0, volume)))

    def is_playing(self) -> bool:
        """Return True if music is playing"""
        return self.music.get_busy()

    def update(self, level: int) -> None:
        """Called each frame switches to the appropriate level track.
        """
        self.play_level_music(level)
