package com.maizehealth.assistant.data.remote

import com.maizehealth.assistant.domain.model.FarmField
import com.maizehealth.assistant.domain.model.FarmStatus
import com.maizehealth.assistant.domain.model.InsightData
import com.maizehealth.assistant.domain.model.ScanHistoryItem
import com.maizehealth.assistant.domain.model.ScanResult
import com.maizehealth.assistant.domain.model.User
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST

data class LoginRequest(val email: String, val password: String)
data class RegisterRequest(val name: String, val email: String, val password: String)
data class ChatRequest(
    val message: String,
    val language: String = "en",
    val diseaseName: String? = null,
    val confidence: Float? = null,
    val severity: String? = null,
    val overview: String? = null,
    val aiAdvice: String? = null,
    val treatment: List<String>? = null,
    val prevention: List<String>? = null,
    val symptoms: List<String>? = null,
)

interface MaizeApiService {
    @POST("auth/login")
    suspend fun login(@Body request: LoginRequest): User

    @POST("auth/register")
    suspend fun register(@Body request: RegisterRequest): User

    @GET("user/profile")
    suspend fun getProfile(): User

    @GET("dashboard/status")
    suspend fun getFarmStatus(): FarmStatus

    @POST("scan/image")
    suspend fun uploadScan(@Body imageBase64: Map<String, String>): ScanResult

    @GET("scan/history")
    suspend fun getScanHistory(): List<ScanHistoryItem>

    @GET("fields")
    suspend fun getFields(): List<FarmField>

    @POST("fields")
    suspend fun addField(@Body field: FarmField): FarmField

    @GET("reports")
    suspend fun getReports(): InsightData

    @POST("chat")
    suspend fun sendChat(@Body request: ChatRequest): Map<String, String>
}
