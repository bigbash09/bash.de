using UnityEngine;

namespace EDH
{
    /// <summary>What is remembered: comfort settings, the visitor's rank and the study they made.</summary>
    public static class Session
    {
        public static bool returning;       // coming back from a world, so skip the welcome

        public static bool Captions { get { return PlayerPrefs.GetInt("edh.captions", 1) == 1; } set { PlayerPrefs.SetInt("edh.captions", value ? 1 : 0); } }
        public static float Volume { get { return PlayerPrefs.GetFloat("edh.volume", 0.8f); } set { PlayerPrefs.SetFloat("edh.volume", value); } }
        public static bool Seated { get { return PlayerPrefs.GetInt("edh.seated", 0) == 1; } set { PlayerPrefs.SetInt("edh.seated", value ? 1 : 0); } }
        public static bool Apprentice { get { return PlayerPrefs.GetInt("edh.apprentice", 0) == 1; } set { PlayerPrefs.SetInt("edh.apprentice", value ? 1 : 0); } }
        /// <summary>Scrap names in the order they were fixed into the frame, separated by commas.</summary>
        public static string Study { get { return PlayerPrefs.GetString("edh.study", ""); } set { PlayerPrefs.SetString("edh.study", value); } }

        public static void Save() { PlayerPrefs.Save(); }
    }
}
