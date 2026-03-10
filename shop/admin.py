import csv
import uuid
from django.contrib import admin
from django.http import JsonResponse, HttpResponse
from django.urls import path
from .models import Station


@admin.register(Station)
class StationAdmin(admin.ModelAdmin):
    change_list_template = "admin/shop/station/change_list.html"
    change_form_template = "admin/shop/station/change_form.html"

    list_display = (
        "station_code",
        "station_name",
        "address",
        "latitude",
        "longitude",
        "phone",
        "status",
    )

    search_fields = ("station_code", "station_name", "phone")

    list_filter = ("status",)

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}

        all_stations = Station.objects.all().order_by("id")
        total = all_stations.count()
        active = all_stations.filter(status="active").count()
        inactive = total - active

        extra_context["total_stations"] = total
        extra_context["active_stations"] = active
        extra_context["inactive_stations"] = inactive
        extra_context["stations_list"] = all_stations

        return super().changelist_view(request, extra_context=extra_context)

    def get_urls(self):
        custom_urls = [
            path(
                "add-station-ajax/",
                self.admin_site.admin_view(self.add_station_ajax),
                name="shop_station_add_ajax",
            ),
            path(
                "delete-station-ajax/",
                self.admin_site.admin_view(self.delete_station_ajax),
                name="shop_station_delete_ajax",
            ),
            path(
                "export-csv/",
                self.admin_site.admin_view(self.export_csv),
                name="shop_station_export_csv",
            ),
        ]
        return custom_urls + super().get_urls()

    def export_csv(self, request):
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="stations.csv"'
        response.write("\ufeff")  # BOM for Excel UTF-8

        writer = csv.writer(response)
        writer.writerow(["ID", "Mã trạm", "Tên trạm", "Địa chỉ", "Latitude", "Longitude", "Điện thoại", "Trạng thái"])

        stations = Station.objects.all().order_by("id")
        for idx, s in enumerate(stations, 1):
            status_label = "Hoạt động" if s.status == "active" else "Ngừng hoạt động"
            writer.writerow([idx, s.station_code, s.station_name, s.address, s.latitude, s.longitude, s.phone, status_label])

        return response

    def delete_station_ajax(self, request):
        if request.method != "POST":
            return JsonResponse({"success": False, "message": "Method not allowed"}, status=405)

        station_id = request.POST.get("station_id")
        if not station_id:
            return JsonResponse({"success": False, "message": "Thiếu ID trạm"})

        try:
            station = Station.objects.get(id=station_id)
            station.delete()
            return JsonResponse({"success": True, "message": "Xóa trạm thành công!"})
        except Station.DoesNotExist:
            return JsonResponse({"success": False, "message": "Không tìm thấy trạm"})
        except Exception as e:
            return JsonResponse({"success": False, "message": f"Lỗi: {str(e)}"})

    def add_station_ajax(self, request):
        if request.method != "POST":
            return JsonResponse({"success": False, "message": "Method not allowed"}, status=405)

        errors = {}
        station_name = request.POST.get("station_name", "").strip()
        address = request.POST.get("address", "").strip()
        latitude = request.POST.get("latitude", "").strip()
        longitude = request.POST.get("longitude", "").strip()
        phone = request.POST.get("phone", "").strip()
        status = request.POST.get("status", "active").strip()

        if not station_name:
            errors["station_name"] = ["Vui lòng nhập tên trạm"]
        if not address:
            errors["address"] = ["Vui lòng nhập địa chỉ"]
        if not phone:
            errors["phone"] = ["Vui lòng nhập số điện thoại"]

        # Validate latitude
        if not latitude:
            errors["latitude"] = ["Vui lòng nhập latitude"]
        else:
            try:
                lat_val = float(latitude)
                if lat_val < -90 or lat_val > 90:
                    errors["latitude"] = ["Latitude phải nằm trong khoảng -90 đến 90"]
            except ValueError:
                errors["latitude"] = ["Latitude không hợp lệ"]

        # Validate longitude
        if not longitude:
            errors["longitude"] = ["Vui lòng nhập longitude"]
        else:
            try:
                lng_val = float(longitude)
                if lng_val < -180 or lng_val > 180:
                    errors["longitude"] = ["Longitude phải nằm trong khoảng -180 đến 180"]
            except ValueError:
                errors["longitude"] = ["Longitude không hợp lệ"]

        if errors:
            return JsonResponse({"success": False, "errors": errors})

        # Generate station code
        station_code = f"STN-{uuid.uuid4().hex[:8].upper()}"

        try:
            Station.objects.create(
                station_code=station_code,
                station_name=station_name,
                address=address,
                latitude=latitude,
                longitude=longitude,
                phone=phone,
                status=status,
            )
            return JsonResponse({"success": True, "message": "Thêm trạm thành công!"})
        except Exception as e:
            return JsonResponse({"success": False, "message": f"Lỗi: {str(e)}"})