package com.maizehealth.assistant.data.repository

import com.maizehealth.assistant.BuildConfig
import com.maizehealth.assistant.data.remote.MaizeApiService
import com.maizehealth.assistant.domain.model.ChatMessage
import com.maizehealth.assistant.domain.model.FarmField
import com.maizehealth.assistant.domain.model.FarmStatus
import com.maizehealth.assistant.domain.model.InsightData
import com.maizehealth.assistant.domain.model.RiskLevel
import com.maizehealth.assistant.domain.model.ScanHistoryItem
import com.maizehealth.assistant.domain.model.ScanResult
import com.maizehealth.assistant.domain.model.ScanStatus
import com.maizehealth.assistant.domain.model.Severity
import com.maizehealth.assistant.domain.model.TrendPoint
import com.maizehealth.assistant.domain.model.User
import com.maizehealth.assistant.domain.model.WeatherInfo
import javax.inject.Inject
import javax.inject.Singleton
import org.json.JSONObject
import retrofit2.HttpException

@Singleton
class MaizeRepository @Inject constructor(
    private val api: MaizeApiService
) {
    private var lastScanResult: ScanResult? = null

    fun getLastScanResult(): ScanResult? = lastScanResult
    suspend fun login(email: String, password: String): Result<User> = runCatching {
        api.login(com.maizehealth.assistant.data.remote.LoginRequest(email, password))
    }.recoverCatching { mockUser() }

    suspend fun register(name: String, email: String, password: String): Result<User> =
        runCatching {
            api.register(com.maizehealth.assistant.data.remote.RegisterRequest(name, email, password))
        }.recoverCatching { mockUser(name, email) }

    suspend fun getFarmStatus(): FarmStatus = runCatching { api.getFarmStatus() }
        .getOrElse { mockFarmStatus() }

    suspend fun getScanHistory(): List<ScanHistoryItem> =
        runCatching { api.getScanHistory() }.getOrElse { mockScanHistory() }

    suspend fun getFields(): List<FarmField> =
        runCatching { api.getFields() }.getOrElse { mockFields() }

    suspend fun getInsights(): InsightData =
        runCatching { api.getReports() }.getOrElse { mockInsights() }

    suspend fun analyzeScan(imageBase64: String = "", fieldName: String = "North Field"): ScanResult {
        if (imageBase64.isBlank()) {
            throw ScanRejectedException("No image data to analyze.")
        }
        return try {
            val result = api.uploadScan(mapOf("image" to imageBase64, "fieldName" to fieldName))
            lastScanResult = result
            result
        } catch (e: HttpException) {
            if (e.code() == 422) {
                throw ScanRejectedException(parseScanRejectionMessage(e))
            }
            if (BuildConfig.DEBUG) {
                val fallback = mockScanResult()
                lastScanResult = fallback
                return fallback
            }
            throw ScanRejectedException("Scan service unavailable. Check your internet connection and try again.")
        } catch (e: ScanRejectedException) {
            throw e
        } catch (_: Exception) {
            if (BuildConfig.DEBUG) {
                val fallback = mockScanResult()
                lastScanResult = fallback
                return fallback
            }
            throw ScanRejectedException("Scan service unavailable. Check your internet connection and try again.")
        }
    }

    private fun parseScanRejectionMessage(error: HttpException): String {
        val default = "This image does not look like a maize leaf. Please take a clear photo of a plant leaf."
        val body = error.response()?.errorBody()?.string() ?: return default
        return try {
            val root = JSONObject(body)
            when (val detail = root.opt("detail")) {
                is JSONObject -> detail.optString("message", default).ifBlank { default }
                is String -> detail.ifBlank { default }
                else -> default
            }
        } catch (_: Exception) {
            default
        }
    }

    suspend fun sendChatMessage(message: String, language: String = "en"): ChatMessage =
        runCatching {
            val scan = lastScanResult
            val request = com.maizehealth.assistant.data.remote.ChatRequest(
                message = message,
                language = language,
                diseaseName = scan?.diseaseName,
                confidence = scan?.confidence,
                severity = scan?.severity?.label,
                overview = scan?.overview,
                aiAdvice = scan?.aiAdvice,
                treatment = scan?.treatment,
                prevention = scan?.prevention,
                symptoms = scan?.symptoms,
            )
            val response = api.sendChat(request)
            ChatMessage(
                id = System.currentTimeMillis().toString(),
                content = response["response"] ?: response["content"] ?: mockAiResponse(message),
                isFromUser = false,
                timestamp = "Now"
            )
        }.getOrElse { error ->
            if (BuildConfig.DEBUG) {
                ChatMessage(
                    id = System.currentTimeMillis().toString(),
                    content = mockAiResponse(message),
                    isFromUser = false,
                    timestamp = "Now"
                )
            } else {
                ChatMessage(
                    id = System.currentTimeMillis().toString(),
                    content = "Unable to reach the assistant right now. Please check your connection and try again.",
                    isFromUser = false,
                    timestamp = "Now"
                )
            }
        }

    private fun mockUser(name: String = "Nathan", email: String = "nathan@farm.co.ke") = User(
        id = "1",
        name = name,
        email = email,
        phone = "+254 712 345 678",
        county = "Nakuru",
        language = "English",
        farmSize = "5 acres",
        farmerType = "Smallholder"
    )

    private fun mockFarmStatus() = FarmStatus(
        healthyPlantsPercent = 96,
        diseaseAlerts = 2,
        pestAlerts = 1,
        riskLevel = RiskLevel.LOW,
        weather = WeatherInfo(
            temperature = "24°C",
            condition = "Partly Cloudy",
            humidity = "65%"
        )
    )

    private fun mockScanHistory() = listOf(
        ScanHistoryItem("1", "Northern Corn Leaf Blight", "July 5", ScanStatus.DISEASE, 0.92f, "North Field"),
        ScanHistoryItem("2", "Healthy", "July 2", ScanStatus.HEALTHY, 0.98f, "East Field"),
        ScanHistoryItem("3", "Fall Armyworm", "June 29", ScanStatus.PEST, 0.87f, "North Field"),
        ScanHistoryItem("4", "Gray Leaf Spot", "June 22", ScanStatus.DISEASE, 0.85f, "South Field"),
        ScanHistoryItem("5", "Healthy", "June 15", ScanStatus.HEALTHY, 0.96f, "East Field")
    )

    private fun mockFields() = listOf(
        FarmField("1", "North Field", "2.5", "-0.3031, 36.0800", "March 15, 2026", "H614D", "Vegetative", 94),
        FarmField("2", "East Field", "1.8", "-0.3045, 36.0815", "March 20, 2026", "DK8031", "Tasseling", 98),
        FarmField("3", "South Field", "1.2", "-0.3055, 36.0790", "April 1, 2026", "H614D", "Silking", 88)
    )

    private fun mockInsights() = InsightData(
        diseaseTrend = listOf(
            TrendPoint("Jan", 2f), TrendPoint("Feb", 1f), TrendPoint("Mar", 3f),
            TrendPoint("Apr", 2f), TrendPoint("May", 4f), TrendPoint("Jun", 3f), TrendPoint("Jul", 2f)
        ),
        pestTrend = listOf(
            TrendPoint("Jan", 1f), TrendPoint("Feb", 0f), TrendPoint("Mar", 2f),
            TrendPoint("Apr", 1f), TrendPoint("May", 3f), TrendPoint("Jun", 2f), TrendPoint("Jul", 1f)
        ),
        healthyTrend = listOf(
            TrendPoint("Jan", 88f), TrendPoint("Feb", 90f), TrendPoint("Mar", 87f),
            TrendPoint("Apr", 91f), TrendPoint("May", 89f), TrendPoint("Jun", 94f), TrendPoint("Jul", 96f)
        ),
        estimatedYield = "8.2 tons/acre",
        monthlyReport = "Your crops show strong health this month. Disease incidents decreased by 15% compared to last month."
    )

    private fun mockScanResult() = ScanResult(
        id = "scan_${System.currentTimeMillis()}",
        diseaseName = "Northern Corn Leaf Blight",
        confidence = 0.92f,
        severity = Severity.MODERATE,
        affectedArea = "15% of leaf surface",
        riskLevel = RiskLevel.MEDIUM,
        overview = "Northern Corn Leaf Blight is a fungal disease caused by Exserohilum turcicum. It appears as long, elliptical gray-green lesions on leaves.",
        symptoms = listOf(
            "Long elliptical gray-green lesions on leaves",
            "Lesions turn tan with dark borders",
            "Starts on lower leaves, spreads upward",
            "Severe cases cause premature leaf death"
        ),
        causes = listOf(
            "Fungal pathogen Exserohilum turcicum",
            "High humidity and moderate temperatures",
            "Crop residue from previous season",
            "Susceptible maize varieties"
        ),
        treatment = listOf(
            "Apply fungicide (Mancozeb or Propiconazole)",
            "Remove and destroy infected plant debris",
            "Improve field drainage",
            "Apply treatment within 7 days for best results"
        ),
        prevention = listOf(
            "Plant resistant maize varieties",
            "Rotate crops annually",
            "Ensure proper plant spacing",
            "Monitor fields weekly during rainy season"
        ),
        aiAdvice = "Based on the scan, I recommend applying a fungicide within the next 48 hours. Focus treatment on the lower canopy where lesions are most concentrated. Monitor adjacent plants for early signs.",
        scannedAt = "Today, 2:34 PM",
        fieldName = "North Field"
    )

    private fun mockAiResponse(message: String): String = when {
        message.contains("yellow", ignoreCase = true) ->
            "Yellowing leaves can indicate nitrogen deficiency, water stress, or disease. Please upload a clear photo of the affected leaves so I can analyze the pattern and give you specific advice."
        message.contains("worm", ignoreCase = true) || message.contains("pest", ignoreCase = true) ->
            "Fall armyworm is a common pest in maize. Look for ragged holes in leaves and frass (insect droppings) in the whorl. Early detection is key — would you like treatment recommendations?"
        message.contains("fungicide", ignoreCase = true) ->
            "For Northern Corn Leaf Blight, I recommend Mancozeb (preventive) or Propiconazole (curative). Apply in the early morning when leaves are dry. Always follow label instructions for dosage."
        else ->
            "I'm your AI agronomist, specialized in maize farming. I can help identify diseases, pests, nutrient deficiencies, and recommend treatments. Upload a photo or describe what you're seeing on your crop."
    }
}
