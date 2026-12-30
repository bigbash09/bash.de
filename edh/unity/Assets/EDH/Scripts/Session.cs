using UnityEngine;

namespace EDH
{
    /// <summary>What is remembered on this headset: comfort settings, goals reached, and the two things the visitor made.</summary>
    public static class Session
    {
        public static bool returning;       // coming back from a world, so skip the welcome
        public static string from = "";     // which world the visitor has just finished

        static bool Get(string k, bool d = false) { return PlayerPrefs.GetInt("edh." + k, d ? 1 : 0) == 1; }
        static void Put(string k, bool v) { PlayerPrefs.SetInt("edh." + k, v ? 1 : 0); }

        public static bool Captions { get { return Get("captions", true); } set { Put("captions", value); } }
        public static float Volume { get { return PlayerPrefs.GetFloat("edh.volume", 0.8f); } set { PlayerPrefs.SetFloat("edh.volume", value); } }
        public static bool Seated { get { return Get("seated"); } set { Put("seated", value); } }

        public static bool Apprentice { get { return Get("apprentice"); } set { Put("apprentice", value); } }
        public static bool StudyPlaced { get { return Get("studyplaced"); } set { Put("studyplaced", value); } }
        public static bool ClothPlaced { get { return Get("clothplaced"); } set { Put("clothplaced", value); } }
        public static bool Compared { get { return Get("compared"); } set { Put("compared", value); } }

        /// <summary>Scrap names in the order they were fixed into the frame, separated by commas.</summary>
        public static string Study { get { return PlayerPrefs.GetString("edh.study", ""); } set { PlayerPrefs.SetString("edh.study", value); } }
        /// <summary>The printed cloth, as written by ClothData.</summary>
        public static string Cloth { get { return PlayerPrefs.GetString("edh.cloth", ""); } set { PlayerPrefs.SetString("edh.cloth", value); } }

        public static readonly string[] Goals = { "b1", "b2", "b3", "a1", "a2", "a3" };
        public static bool Goal(string id) { return Get("goal." + id); }
        public static void Reach(string id) { if (Goal(id)) return; Put("goal." + id, true); Save(); }

        /// <summary>A clean passport for the next visitor. Comfort settings go back to normal too.</summary>
        public static void NewVisitor()
        {
            foreach (var k in new[] { "captions", "volume", "seated", "apprentice", "studyplaced", "clothplaced", "compared", "study", "cloth" }) PlayerPrefs.DeleteKey("edh." + k);
            foreach (var g in Goals) PlayerPrefs.DeleteKey("edh.goal." + g);
            returning = false; from = ""; Save();
        }

        public static void Save() { PlayerPrefs.Save(); }
    }
}
