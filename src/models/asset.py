import enum
import datetime
from sqlmodel import Field, SQLModel
"""
Asset
	asset_id — PK
	name
	category
	brand
	model
	specifications
	supplier
	purchase_date
	purchase_price
	warranty_expiry
	department (資產所屬部門)
	custodian_id — FK (資產的保管人編號)
	status
"""
class Status(str, enum.Enum):
    AVAILABLE = "available"
    IN_USE = "in_use"
    UNDER_MAINTENANCE = "under_maintenance"
    RETIRED = "retired"
"""
主管新增了 -> available 預設的方式ok
有指派管理者的話->in_use ok
員工申請了維修 -> under_maintenance
主管刪除資產 -> retired ok
"""
class AssetBase(SQLModel):
    name :str
    category :str
    brand : str
    model :str
    specifications :str
    supplier :str
    purchase_date : datetime.date
    purchase_price : float
    warranty_expiry:datetime.date
    department : str

class AssetDB(AssetBase,table = True):
    __tablename__ = "assets"
    version_id: int = Field(default=1, nullable=False)
    asset_id : int | None = Field(default=None, primary_key=True)
    custodian_id : int | None = Field(default=None, foreign_key="employees.employee_id",index=True)
    status : Status = Status.AVAILABLE

# 告訴 SQLAlchemy 用這個欄位做樂觀鎖版本控制
# 在類別外指定，此時 AssetDB.version 已經是資料庫欄位屬性
AssetDB.__mapper_args__ = {
        "version_id_col": AssetDB.version_id
    }
    

    
class AssetPublic(AssetBase):
    asset_id : int  
    custodian_id : int | None = None
    status: Status

class AssetCreate(AssetBase):
    custodian_id: int | None = None

class AssetUpdate(SQLModel):
    name :str | None =None
    category :str | None =None
    brand : str | None =None
    model :str | None =None
    specifications :str | None =None
    supplier :str | None =None
    purchase_date : datetime.date | None =None
    purchase_price : float  | None =None
    warranty_expiry:datetime.date | None =None
    department : str | None =None
    custodian_id: int | None = None

