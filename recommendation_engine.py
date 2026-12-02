import pandas as pd

class IDPRecommender:
    def __init__(self, catalog_path="learning_catalog.csv"):
        """Initializes the recommender with the learning catalog dataset."""
        try:
            self.df_catalog = pd.read_csv(catalog_path)
        except Exception:
            # Fallback mock catalog if file is missing
            self.df_catalog = pd.DataFrame({
                "resource_id": ["RES_01", "RES_02", "RES_03", "RES_04", "RES_05"],
                "skill": ["Python", "System Design", "Docker & Kubernetes", "Leadership", "SQL & Databases"],
                "title": ["Advanced Python", "System Architecture", "Containerization", "Engineering Leadership", "Database Optimization"],
                "type": ["Online Course", "Internal Workshop", "Internal Project", "Mentorship", "Online Course"],
                "level_boost": [2, 3, 2, 2, 2]
            })

    def generate_recommendations(self, gap_df):
        """
        Generates ranked recommendations based on detected skill gaps.
        Uses fallback matching if exact skill names aren't found in the catalog.
        """
        recommendations = []

        if gap_df.empty:
            return pd.DataFrame()

        for _, row in gap_df.iterrows():
            target_skill = row["Skill"]
            gap_score = row["Skill_Gap_Score"]
            priority = row["Priority"]

            # Skip if there is no gap
            if gap_score <= 0:
                continue

            # 1. Try exact match first
            matched_resources = self.df_catalog[
                self.df_catalog["skill"].str.lower() == target_skill.lower()
            ].copy()

            # 2. If no exact match, fallback to partial keyword matching
            if matched_resources.empty:
                matched_resources = self.df_catalog[
                    self.df_catalog["skill"].str.lower().str.contains(target_skill.lower()[:4], na=False)
                ].copy()

            # 3. If still empty, grab top resources from catalog as generic recommendations
            if matched_resources.empty and not self.df_catalog.empty:
                matched_resources = self.df_catalog.head(2).copy()
                matched_resources["skill"] = target_skill

            # Compute Relevance & Match Scores
            for _, res_row in matched_resources.iterrows():
                level_boost = res_row.get("level_boost", 2)
                match_score = gap_score * level_boost

                recommendations.append({
                    "resource_id": res_row.get("resource_id", "RES_GEN"),
                    "title": res_row.get("title", f"Training for {target_skill}"),
                    "skill": target_skill,
                    "type": res_row.get("type", "Online Course"),
                    "level_boost": level_boost,
                    "Skill_Gap_Targeted": gap_score,
                    "Priority": priority,
                    "Match_Score": match_score
                })

        recs_df = pd.DataFrame(recommendations)

        if not recs_df.empty:
            # Sort by highest Match Score first
            recs_df = recs_df.sort_values(by="Match_Score", ascending=False).reset_index(drop=True)

        return recs_df