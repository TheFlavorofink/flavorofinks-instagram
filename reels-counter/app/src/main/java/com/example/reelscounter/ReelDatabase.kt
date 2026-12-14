package com.example.reelscounter

import androidx.room.Dao
import androidx.room.Database
import androidx.room.Entity
import androidx.room.Insert
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.RoomDatabase

@Entity(tableName = "reels")
data class ReelEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val startMs: Long,
    val durationMs: Long = 0,
)

@Dao
interface ReelDao {

    @Insert
    suspend fun insert(reel: ReelEntity): Long

    /** Adds watch time to the most recent reel row. No-op when the table is empty. */
    @Query("UPDATE reels SET durationMs = durationMs + :ms WHERE id = (SELECT MAX(id) FROM reels)")
    suspend fun addWatchToLatest(ms: Long)

    @Query("SELECT * FROM reels WHERE startMs >= :since ORDER BY startMs")
    suspend fun since(since: Long): List<ReelEntity>

    @Query("SELECT COUNT(*) FROM reels WHERE startMs >= :from AND startMs < :to")
    suspend fun countBetween(from: Long, to: Long): Int

    @Query("DELETE FROM reels WHERE startMs < :before")
    suspend fun deleteBefore(before: Long)
}

@Database(entities = [ReelEntity::class], version = 1, exportSchema = false)
abstract class ReelDatabase : RoomDatabase() {
    abstract fun reelDao(): ReelDao
}
